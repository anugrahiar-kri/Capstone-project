import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import database
import app.main as main
from app.main import app


@pytest.fixture
def client(monkeypatch, tmp_path):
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
    # 8 endpoints: POST/GET /devices, GET /devices/summary, GET /devices/{device_id}, GET /devices/{device_id}/probe, PATCH /devices/{device_id}/status, GET /alerts, GET /health, GET /analytics/devices
    assert sum(len(methods) for methods in schema["paths"].values()) == 9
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
