from app.repositories.contracts import DeviceRepository
from app.events import create_offline_alert
import structlog

logger = structlog.get_logger("app.service")


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepository):
        self.repository = repository

    def register(self, device_id: str, name: str, device_type: str, 
                 ip_address: str, status: str) -> dict:
        """Register a new device."""
        if self.repository.get_device(device_id) is not None:
            logger.warning("device_registration_failed", device_id=device_id, reason="duplicate")
            raise DeviceAlreadyExistsError(f"Device {device_id} already exists")
        
        device_data = {
            "device_id": device_id,
            "name": name,
            "device_type": device_type,
            "ip_address": ip_address,
            "status": status
        }
        result = self.repository.add_device(device_id, device_data)
        logger.info("device_registered", device_id=device_id, name=name, device_type=device_type)
        return result

    def list(self) -> list:
        """List all devices."""
        devices = self.repository.list_devices()
        logger.debug("devices_listed", count=len(devices))
        return devices

    def get(self, device_id: str) -> dict:
        """Get a device by ID."""
        device = self.repository.get_device(device_id)
        if device is None:
            logger.warning("device_not_found", device_id=device_id)
            raise DeviceNotFoundError(f"Device {device_id} not found")
        logger.debug("device_retrieved", device_id=device_id)
        return device

    def update_status(self, device_id: str, new_status: str) -> dict:
        """Update device status."""
        existing_device = self.repository.get_device(device_id)
        if existing_device is None:
            logger.warning("device_update_failed", device_id=device_id, reason="not_found")
            raise DeviceNotFoundError(f"Device {device_id} not found")
        
        old_status = existing_device["status"]
        
        updated_device = self.repository.update_status(device_id, new_status)
        
        logger.info("device_status_changed", device_id=device_id, old_status=old_status, new_status=new_status)
        
        if old_status == "online" and new_status == "offline":
            create_offline_alert(self.repository, device_id)
        
        return updated_device

    def get_device_summary(self) -> dict:
        """Get a summary of all devices with counts and unique types."""
        devices = self.repository.list_devices()
        
        total_devices = len(devices)
        online_count = sum(1 for d in devices if d["status"] == "online")
        offline_count = sum(1 for d in devices if d["status"] == "offline")
        
        # Get unique device types and sort them
        unique_types = sorted(set(d["device_type"] for d in devices))
        
        logger.debug("summary_computed", total=total_devices, online=online_count, offline=offline_count)
        
        return {
            "total_devices": total_devices,
            "online_count": online_count,
            "offline_count": offline_count,
            "device_types": unique_types
        }
