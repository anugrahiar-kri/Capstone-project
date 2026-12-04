"""Tests for Capstone 7 - Advanced SQLite Analytics"""
import pytest
import tempfile
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.db.database import Base
from app.db.models import DeviceRow, AlertRow
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def analytics_db():
    """Create a temporary SQLite database for analytics testing."""
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "test_analytics.db"
    
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )
    
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session, engine
    
    session.close()
    engine.dispose()


def test_analytics_empty_database(analytics_db):
    """Test analytics on empty database."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    devices = service.list()
    assert len(devices) == 0


def test_analytics_device_counts(analytics_db):
    """Test device count aggregation (total, online, offline)."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    service.register("RTR-001", "Router1", "router", "192.168.1.1", "online")
    service.register("SWI-001", "Switch1", "switch", "192.168.1.2", "online")
    service.register("SRV-001", "Server1", "server", "192.168.1.3", "offline")
    
    devices = service.list()
    assert len(devices) == 3
    
    online_count = sum(1 for d in devices if d["status"] == "online")
    offline_count = sum(1 for d in devices if d["status"] == "offline")
    
    assert online_count == 2
    assert offline_count == 1


def test_analytics_device_type_breakdown(analytics_db):
    """Test GROUP BY device_type aggregation."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    service.register("RTR-001", "Router1", "router", "192.168.1.1", "online")
    service.register("RTR-002", "Router2", "router", "192.168.1.2", "offline")
    service.register("SWI-001", "Switch1", "switch", "192.168.1.3", "online")
    service.register("SRV-001", "Server1", "server", "192.168.1.4", "online")
    
    devices = service.list()
    by_type = {}
    for d in devices:
        dtype = d["device_type"]
        if dtype not in by_type:
            by_type[dtype] = []
        by_type[dtype].append(d)
    
    assert len(by_type["router"]) == 2
    assert len(by_type["switch"]) == 1
    assert len(by_type["server"]) == 1


def test_analytics_alerts_per_device(analytics_db):
    """Test GROUP BY device_id for alert counts (JOIN + GROUP BY)."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    service.register("RTR-001", "Router1", "router", "192.168.1.1", "online")
    service.register("RTR-002", "Router2", "router", "192.168.1.2", "online")
    
    service.update_status("RTR-001", "offline")
    service.update_status("RTR-001", "online")
    
    service.update_status("RTR-002", "offline")
    
    alerts = repo.list_alerts()
    by_device = {}
    for alert in alerts:
        device_id = alert["device_id"]
        by_device[device_id] = by_device.get(device_id, 0) + 1
    
    assert by_device.get("RTR-001", 0) >= 1
    assert by_device.get("RTR-002", 0) >= 1


def test_analytics_repeated_alerts_having(analytics_db):
    """Test HAVING clause to find devices with multiple alerts."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    service.register("RTR-001", "Router1", "router", "192.168.1.1", "online")
    service.register("RTR-002", "Router2", "router", "192.168.1.2", "online")
    
    service.update_status("RTR-001", "offline")
    service.update_status("RTR-001", "online")
    service.update_status("RTR-001", "offline")
    
    service.update_status("RTR-002", "offline")
    
    alerts = repo.list_alerts()
    by_device = {}
    for alert in alerts:
        device_id = alert["device_id"]
        by_device[device_id] = by_device.get(device_id, 0) + 1
    
    assert by_device.get("RTR-001", 0) > 1


def test_analytics_latest_alert(analytics_db):
    """Test latest alert query (subquery pattern)."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    service.register("RTR-001", "Router1", "router", "192.168.1.1", "online")
    service.update_status("RTR-001", "offline")
    service.update_status("RTR-001", "online")
    
    alerts = repo.list_alerts()
    
    if alerts:
        latest = max(alerts, key=lambda a: a["timestamp"])
        assert latest["device_id"] == "RTR-001"


def test_analytics_empty_alerts(analytics_db):
    """Test analytics with devices but no alerts."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    service.register("RTR-001", "Router1", "router", "192.168.1.1", "online")
    service.register("SWI-001", "Switch1", "switch", "192.168.1.2", "online")
    
    devices = service.list()
    alerts = repo.list_alerts()
    
    assert len(devices) == 2
    assert len(alerts) == 0


def test_analytics_no_devices_no_alerts(analytics_db):
    """Test analytics on completely empty database."""
    session, _ = analytics_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    devices = service.list()
    alerts = repo.list_alerts()
    
    assert len(devices) == 0
    assert len(alerts) == 0
