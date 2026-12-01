from datetime import datetime, timezone
from app.repositories.device_repository import InMemoryDeviceRepository


def create_offline_alert(repository: InMemoryDeviceRepository, device_id: str) -> None:
    """Create an offline alert when a device transitions from online to offline."""
    message = f"Device {device_id} changed from online to offline"
    timestamp = datetime.now(timezone.utc).isoformat()
    
    alert_data = {
        "device_id": device_id,
        "message": message,
        "timestamp": timestamp
    }
    
    repository.save_alert(alert_data)
