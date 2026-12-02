from typing import Protocol, Dict, List, Any, Optional


class DeviceRepository(Protocol):
    """Protocol for device repository implementations."""
    
    def add_device(self, device_id: str, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a device to the repository."""
        ...

    def list_devices(self) -> List[Dict[str, Any]]:
        """Return a list of all devices."""
        ...

    def get_device(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Get a device by ID."""
        ...

    def update_status(self, device_id: str, status: str) -> Dict[str, Any]:
        """Update device status."""
        ...

    def save_alert(self, alert_data: Dict[str, Any]) -> None:
        """Save an alert to the repository."""
        ...

    def list_alerts(self) -> List[Dict[str, Any]]:
        """Return a list of all alerts."""
        ...
