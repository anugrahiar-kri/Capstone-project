import pytest
from http.cookies import SimpleCookie
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import database
import app.auth as auth
import app.main as main
from app.main import app


@pytest.fixture
def raw_client(monkeypatch, tmp_path):
    monkeypatch.setenv("NETPULSE_USERNAME", "test-user")
    monkeypatch.setenv("NETPULSE_PASSWORD", "test-password")
    engine = create_engine(
        f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=engine))
    monkeypatch.setattr(main, "engine", engine)
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        engine.dispose()


@pytest.fixture
def client(raw_client):
    response = raw_client.post("/auth/login", json={"username": "test-user", "password": "test-password"})
    assert response.status_code == 200
    return raw_client


def test_login_protects_api_and_logout_revokes_session(raw_client):
    assert raw_client.get("/health").status_code == 200
    for path in ("/devices", "/devices/summary", "/alerts", "/analytics/devices"):
        assert raw_client.get(path).status_code == 401
    assert raw_client.post("/devices", json={}).status_code == 401
    assert raw_client.patch("/devices/example/status", json={}).status_code == 401
    assert raw_client.post("/auth/login", json={"username": "test-user", "password": "wrong"}).status_code == 401

    response = raw_client.post("/auth/login", json={"username": "test-user", "password": "test-password"})
    assert response.status_code == 200
    assert "httponly" in response.headers["set-cookie"].lower()
    token = raw_client.cookies.get("netpulse_session")
    assert raw_client.get("/auth/session").status_code == 200
    assert raw_client.get("/devices").status_code == 200
    assert raw_client.post("/auth/logout").status_code == 200
    assert raw_client.get("/devices").status_code == 401
    raw_client.cookies.set("netpulse_session", token)
    assert raw_client.get("/auth/session").status_code == 401


def test_login_rejects_untrusted_origins_and_missing_configuration(raw_client, monkeypatch):
    credentials = {"username": "test-user", "password": "test-password"}
    assert raw_client.post("/auth/login", json=credentials, headers={"Origin": "http://evil.example"}).status_code == 403
    monkeypatch.delenv("NETPULSE_PASSWORD")
    assert raw_client.post("/auth/login", json=credentials).status_code == 503


def test_authenticated_requests_reject_untrusted_origins(client):
    assert client.get("/devices", headers={"Origin": "http://evil.example"}).status_code == 403
    assert client.post("/auth/logout", headers={"Origin": "http://evil.example"}).status_code == 403
    assert client.get("/devices").status_code == 200


def test_expired_session_is_rejected(raw_client, monkeypatch):
    monkeypatch.setattr(auth, "SESSION_SECONDS", 0)
    response = raw_client.post("/auth/login", json={"username": "test-user", "password": "test-password"})
    cookie = SimpleCookie()
    cookie.load(response.headers["set-cookie"])
    token = cookie["netpulse_session"].value
    assert raw_client.get("/auth/session", headers={"Cookie": f"netpulse_session={token}"}).status_code == 401


def test_endpoints_and_transition(client):
    device = {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
    }
    assert client.get("/health").json() == {"status": "ok"}
    assert client.post("/devices", json=device).status_code == 201
    assert client.post("/devices", json=device).status_code == 409
    assert len(client.get("/devices").json()) == 1
    assert client.get("/devices/RTR-101").json() == device
    assert client.get("/devices/missing").status_code == 404
    assert client.patch("/devices/missing/status", json={"status": "offline"}).status_code == 404
    for _ in range(2):
        response = client.patch("/devices/RTR-101/status", json={"status": "offline"})
        assert response.status_code == 200
        assert response.json()["status"] == "offline"
    alerts = client.get("/alerts").json()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"


@pytest.mark.parametrize(
    "change",
    [
        {"ip_address": "not-an-ip"},
        {"ip_address": "2001:db8::1"},
        {"device_type": "firewall"},
        {"status": "unknown"},
    ],
)
def test_invalid_device_returns_422(client, change):
    device = {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
    }
    device.update(change)
    assert client.post("/devices", json=device).status_code == 422


def test_openapi_contract(client):
    schema = client.get("/openapi.json").json()
    assert sum(len(methods) for methods in schema["paths"].values()) == 12
    assert "409" in schema["paths"]["/devices"]["post"]["responses"]
    assert "404" in schema["paths"]["/devices/{device_id}"]["get"]["responses"]
    assert "404" in schema["paths"]["/devices/{device_id}/status"]["patch"]["responses"]
    assert client.get("/docs").status_code == 200


def test_summary_probe_and_error_responses(client):
    device = {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
    }
    assert client.get("/devices/summary").json()["total_devices"] == 0
    assert client.post("/devices", json=device).status_code == 201
    assert client.post("/devices", json=device).json() == {
        "detail": "Device RTR-101 already exists."
    }
    assert client.get("/devices/missing/probe").status_code == 404
    assert client.get("/devices/missing").json() == {"detail": "Device missing not found."}
    assert client.patch("/devices/RTR-101/status", json={"status": "bad"}).status_code == 422
    client.patch("/devices/RTR-101/status", json={"status": "offline"})
    assert client.get("/devices/summary").json() == {
        "total_devices": 1, "online_count": 0, "offline_count": 1,
        "device_types": ["router"],
    }
    alerts = client.get("/alerts").json()
    assert client.get("/devices/RTR-101/probe").json() == {
        "device_id": "RTR-101", "reachable": True, "simulated": True,
    }
    assert client.get("/devices/RTR-101").json()["status"] == "offline"
    assert client.get("/alerts").json() == alerts


def test_root_redirects_to_swagger(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"
    assert client.get("/").status_code == 200
