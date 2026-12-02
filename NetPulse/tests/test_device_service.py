import pytest
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceService,
    DeviceAlreadyExistsError,
    DeviceNotFoundError
)


@pytest.fixture
def repository():
    """Create a fresh in-memory repository for each test."""
    return InMemoryDeviceRepository()


@pytest.fixture
def service(repository):
    """Create a fresh device service with a fresh repository."""
    return DeviceService(repository)


def test_register_device(service):
    """Test registering a new device."""
    device = service.register(
        "RTR-101",
        "Branch Router",
        "router",
        "192.168.10.1",
        "online"
    )
    
    assert device["device_id"] == "RTR-101"
    assert device["name"] == "Branch Router"
    assert device["device_type"] == "router"
    assert device["ip_address"] == "192.168.10.1"
    assert device["status"] == "online"


def test_register_duplicate_device_raises_error(service):
    """Test that registering a duplicate device raises error."""
    service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    
    with pytest.raises(DeviceAlreadyExistsError):
        service.register("RTR-101", "Another", "router", "192.168.10.2", "online")


def test_get_device(service):
    """Test retrieving a device."""
    service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    
    device = service.get("RTR-101")
    assert device["device_id"] == "RTR-101"
    assert device["name"] == "Router"


def test_get_nonexistent_device_raises_error(service):
    """Test that getting a nonexistent device raises error."""
    with pytest.raises(DeviceNotFoundError):
        service.get("NONEXISTENT")


def test_list_devices(service):
    """Test listing all devices."""
    service.register("RTR-101", "Router 1", "router", "192.168.10.1", "online")
    service.register("SWI-201", "Switch 1", "switch", "192.168.20.1", "online")
    
    devices = service.list()
    assert len(devices) == 2
    assert any(d["device_id"] == "RTR-101" for d in devices)
    assert any(d["device_id"] == "SWI-201" for d in devices)


def test_initial_offline_registration_no_alert(service, repository):
    """Test that registering a device as offline creates no alert."""
    service.register("RTR-101", "Router", "router", "192.168.10.1", "offline")
    
    alerts = repository.list_alerts()
    assert len(alerts) == 0


def test_online_to_offline_transition_creates_alert(service, repository):
    """Test that transitioning from online to offline creates an alert."""
    service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    
    service.update_status("RTR-101", "offline")
    
    alerts = repository.list_alerts()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"
    assert "offline" in alerts[0]["message"]


def test_repeated_offline_no_additional_alert(service, repository):
    """Test that repeated offline updates don't create additional alerts."""
    service.register("RTR-101", "Router", "router", "192.168.10.1", "online")
    service.update_status("RTR-101", "offline")
    
    # Update status to offline again
    service.update_status("RTR-101", "offline")
    
    alerts = repository.list_alerts()
    assert len(alerts) == 1


def test_offline_to_online_no_alert(service, repository):
    """Test that transitioning from offline to online creates no alert."""
    service.register("RTR-101", "Router", "router", "192.168.10.1", "offline")
    
    service.update_status("RTR-101", "online")
    
    alerts = repository.list_alerts()
    assert len(alerts) == 0


def test_update_status_nonexistent_device_raises_error(service):
    """Test that updating status of nonexistent device raises error."""
    with pytest.raises(DeviceNotFoundError):
        service.update_status("NONEXISTENT", "offline")


def test_multiple_devices_independent_alerts(service, repository):
    """Test that alerts are tracked independently per device."""
    service.register("RTR-101", "Router 1", "router", "192.168.10.1", "online")
    service.register("RTR-102", "Router 2", "router", "192.168.10.2", "online")
    
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-102", "offline")
    
    alerts = repository.list_alerts()
    assert len(alerts) == 2
    assert alerts[0]["device_id"] == "RTR-101"
    assert alerts[1]["device_id"] == "RTR-102"


def test_get_device_summary_empty():
    """Test device summary with no devices."""
    repo = InMemoryDeviceRepository()
    service = DeviceService(repo)
    
    summary = service.get_device_summary()
    
    assert summary["total_devices"] == 0
    assert summary["online_count"] == 0
    assert summary["offline_count"] == 0
    assert summary["device_types"] == []


def test_get_device_summary_with_devices():
    """Test device summary with multiple devices of different types and statuses."""
    repo = InMemoryDeviceRepository()
    service = DeviceService(repo)
    
    # Add devices with different types and statuses
    service.register("router-1", "Router 1", "Router", "192.168.1.1", "online")
    service.register("switch-1", "Switch 1", "Switch", "192.168.1.2", "online")
    service.register("pc-1", "PC 1", "PC", "192.168.1.3", "online")
    service.register("router-2", "Router 2", "Router", "192.168.1.4", "online")
    
    # Set some to offline
    service.update_status("switch-1", "offline")
    service.update_status("pc-1", "offline")
    
    summary = service.get_device_summary()
    
    assert summary["total_devices"] == 4
    assert summary["online_count"] == 2  # router-1, router-2
    assert summary["offline_count"] == 2  # switch-1, pc-1
    assert sorted(summary["device_types"]) == ["PC", "Router", "Switch"]


def test_get_device_summary_device_types_sorted():
    """Test that device_types in summary are sorted alphabetically."""
    repo = InMemoryDeviceRepository()
    service = DeviceService(repo)
    
    # Add in non-alphabetical order
    service.register("z-device", "Device Z", "Zebra", "192.168.1.1", "online")
    service.register("a-device", "Device A", "Apple", "192.168.1.2", "online")
    service.register("m-device", "Device M", "Mango", "192.168.1.3", "online")
    
    summary = service.get_device_summary()
    
    # Must be alphabetically sorted
    assert summary["device_types"] == ["Apple", "Mango", "Zebra"]
    assert summary["device_types"] == sorted(summary["device_types"])
