import pytest
import tempfile
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.db.database import Base
from app.db import models
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import (
    DeviceService,
    DeviceAlreadyExistsError,
    DeviceNotFoundError
)


@pytest.fixture
def temp_db():
    """Create a temporary SQLite database for testing."""
    # Create a temporary file
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "test.db"
    
    # Create engine with the temporary database
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session, engine
    
    # Cleanup
    session.close()
    engine.dispose()


@pytest.fixture
def db_repository(temp_db):
    """Create a SQLAlchemy repository with temporary database."""
    session, engine = temp_db
    return SQLAlchemyDeviceRepository(session)


@pytest.fixture
def db_service(db_repository):
    """Create a DeviceService with SQLAlchemy repository."""
    return DeviceService(db_repository)


def test_db_register_device(db_service):
    """Test registering a device in SQLite."""
    device = db_service.register(
        "RTR-101",
        "Branch Router",
        "router",
        "192.168.10.1",
        "online"
    )
    
    assert device["device_id"] == "RTR-101"
    assert device["name"] == "Branch Router"
    assert device["status"] == "online"


def test_db_device_persists_across_sessions(temp_db):
    """Test that device persists across different sessions."""
    session1, engine = temp_db
    
    # Register device in first session
    repo1 = SQLAlchemyDeviceRepository(session1)
    service1 = DeviceService(repo1)
    service1.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    session1.commit()
    session1.close()
    
    # Open new session and verify device exists
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session2 = SessionLocal()
    repo2 = SQLAlchemyDeviceRepository(session2)
    service2 = DeviceService(repo2)
    
    device = service2.get("RTR-101")
    assert device is not None
    assert device["device_id"] == "RTR-101"
    
    session2.close()


def test_db_online_to_offline_alert(db_service, db_repository):
    """Test that online-to-offline transition creates alert in database."""
    db_service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    db_service.update_status("RTR-101", "offline")
    
    alerts = db_repository.list_alerts()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"
    assert "offline" in alerts[0]["message"]


def test_db_repeated_offline_no_duplicate_alert(db_service, db_repository):
    """Test that repeated offline updates don't create duplicate alerts."""
    db_service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    db_service.update_status("RTR-101", "offline")
    db_service.update_status("RTR-101", "offline")
    
    alerts = db_repository.list_alerts()
    assert len(alerts) == 1


def test_db_duplicate_device_error(db_service):
    """Test that duplicate device raises error."""
    db_service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    
    with pytest.raises(DeviceAlreadyExistsError):
        db_service.register("RTR-101", "Another", "router", "192.168.10.2", "online")


def test_db_nonexistent_device_error(db_service):
    """Test that getting nonexistent device raises error."""
    with pytest.raises(DeviceNotFoundError):
        db_service.get("NONEXISTENT")


def test_db_list_devices(db_service):
    """Test listing devices from database."""
    db_service.register("RTR-101", "Router 1", "router", "192.168.10.1", "online")
    db_service.register("SWI-201", "Switch 1", "switch", "192.168.10.2", "online")
    
    devices = db_service.list()
    assert len(devices) == 2


def test_db_device_summary(db_service):
    """Test device summary with database devices."""
    db_service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    db_service.register("SWI-201", "Switch", "switch", "192.168.10.2", "online")
    
    summary = db_service.get_device_summary()
    assert summary["total_devices"] == 2
    assert summary["online_count"] == 2
    assert summary["offline_count"] == 0
    assert sorted(summary["device_types"]) == ["router", "switch"]


def test_db_rollback_atomicity(temp_db):
    """Test that failed transaction rolls back both device and alert."""
    session, engine = temp_db
    repo = SQLAlchemyDeviceRepository(session)
    service = DeviceService(repo)
    
    # Register a device
    service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    session.commit()
    
    # Create a custom session for rollback test
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    test_session = SessionLocal()
    test_repo = SQLAlchemyDeviceRepository(test_session)
    test_service = DeviceService(test_repo)
    
    # Stage status and alert updates
    test_service.update_status("RTR-101", "offline")
    
    # Simulate failure before commit
    test_session.rollback()
    
    # Verify status and alert were NOT saved
    test_session.close()
    
    # Open new session to verify state
    verify_session = SessionLocal()
    verify_repo = SQLAlchemyDeviceRepository(verify_session)
    verify_service = DeviceService(verify_repo)
    
    device = verify_service.get("RTR-101")
    alerts = verify_repo.list_alerts()
    
    # Device should still be online, no alerts
    assert device["status"] == "online"
    assert len(alerts) == 0
    
    verify_session.close()
