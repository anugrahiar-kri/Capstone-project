from typing import Dict, List, Any, Optional
from copy import deepcopy


class InMemoryDeviceRepository:
    def __init__(self):
        self.devices: Dict[str, Dict[str, Any]] = {}
        self.alerts: List[Dict[str, Any]] = []

    def add_device(self, device_id: str, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a device to the repository."""
        self.devices[device_id] = deepcopy(device_data)
        return deepcopy(self.devices[device_id])

    def list_devices(self) -> List[Dict[str, Any]]:
        """Return a list of all devices."""
        return [deepcopy(device) for device in self.devices.values()]

    def get_device(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Get a device by ID."""
        if device_id in self.devices:
            return deepcopy(self.devices[device_id])
        return None

    def update_status(self, device_id: str, status: str) -> Dict[str, Any]:
        """Update device status."""
        if device_id in self.devices:
            self.devices[device_id]["status"] = status
            return deepcopy(self.devices[device_id])
        return None

    def save_alert(self, alert_data: Dict[str, Any]) -> None:
        """Save an alert to the repository."""
        self.alerts.append(deepcopy(alert_data))

    def list_alerts(self) -> List[Dict[str, Any]]:
        """Return a list of all alerts."""
        return [deepcopy(alert) for alert in self.alerts]
