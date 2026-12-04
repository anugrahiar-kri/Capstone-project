import asyncio
from datetime import timedelta

import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)
from app.services.probe import simulate_device_probe


@pytest.fixture
def setup_service():
    repository = InMemoryDeviceRepository()
    return DeviceService(repository), repository


def make_device(status="online"):
    return DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        status=status,
    )


def test_registration_and_copy_isolation(setup_service):
    service, repository = setup_service
    device = service.register(make_device())
    device.name = "Changed"
    assert service.get("RTR-101").name == "Branch Router"
    assert len(service.list()) == 1
    listed = repository.list_devices()
    listed[0].name = "Changed again"
    assert service.get("RTR-101").name == "Branch Router"


def test_duplicate_registration(setup_service):
    service, _ = setup_service
    service.register(make_device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())


def test_missing_device(setup_service):
    service, _ = setup_service
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")


def test_device_summary_empty_and_populated(setup_service):
    service, _ = setup_service
    assert service.get_device_summary().model_dump() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }
    service.register(make_device())
    service.register(DeviceCreate(
        device_id="SW-102", name="Floor Switch", device_type="switch",
        ip_address="192.168.10.2",
    ))
    service.register(DeviceCreate(
        device_id="RTR-103", name="Other Router", device_type="router",
        ip_address="192.168.10.3",
    ))
    service.update_status("RTR-101", "offline")
    assert service.get_device_summary().model_dump() == {
        "total_devices": 3,
        "online_count": 2,
        "offline_count": 1,
        "device_types": ["router", "switch"],
    }


def test_simulated_probe():
    assert asyncio.run(simulate_device_probe("RTR-101")) == {
        "device_id": "RTR-101",
        "reachable": True,
        "simulated": True,
    }


def test_initial_offline_does_not_alert(setup_service):
    service, repository = setup_service
    service.register(make_device("offline"))
    service.update_status("RTR-101", "offline")
    assert repository.list_alerts() == []


def test_alert_only_on_each_online_to_offline_transition(setup_service):
    service, repository = setup_service
    service.register(make_device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    alerts = repository.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert alerts[0].timestamp.utcoffset() == timedelta(0)
    alerts[0].message = "Changed"
    assert repository.list_alerts()[0].message != "Changed"
    service.update_status("RTR-101", "online")
    service.update_status("RTR-101", "offline")
    assert len(repository.list_alerts()) == 2
