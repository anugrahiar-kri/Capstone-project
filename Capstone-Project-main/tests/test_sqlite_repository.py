from datetime import timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import database, models
from app.models import DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def sessions(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    database.Base.metadata.create_all(engine)
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=engine))
    yield
    engine.dispose()


def test_persistence_across_sessions(sessions):
    unit = database.get_session()
    session = next(unit)
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.register(DeviceCreate(
        device_id="RTR-101", name="Branch Router", device_type="router",
        ip_address="192.168.10.1",
    ))
    with pytest.raises(StopIteration):
        next(unit)

    unit = database.get_session()
    session = next(unit)
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    with pytest.raises(StopIteration):
        next(unit)

    unit = database.get_session()
    session = next(unit)
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    assert service.get("RTR-101").status == "offline"
    assert service.get_device_summary().offline_count == 1
    assert len(service.list_alerts()) == 1
    assert service.list_alerts()[0].timestamp.utcoffset() == timedelta(0)
    with pytest.raises(StopIteration):
        next(unit)


def test_status_and_alert_rollback_together(sessions):
    unit = database.get_session()
    session = next(unit)
    DeviceService(SQLAlchemyDeviceRepository(session)).register(DeviceCreate(
        device_id="RTR-101", name="Branch Router", device_type="router",
        ip_address="192.168.10.1",
    ))
    with pytest.raises(StopIteration):
        next(unit)

    unit = database.get_session()
    session = next(unit)
    DeviceService(SQLAlchemyDeviceRepository(session)).update_status("RTR-101", "offline")
    session.flush()
    with pytest.raises(RuntimeError, match="injected failure"):
        unit.throw(RuntimeError("injected failure"))

    unit = database.get_session()
    session = next(unit)
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    assert service.get("RTR-101").status == "online"
    assert service.list_alerts() == []
    with pytest.raises(StopIteration):
        next(unit)
