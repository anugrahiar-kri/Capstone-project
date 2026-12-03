from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select
import uuid
from app.db.models import DeviceRow, AlertRow
from app.repositories.contracts import DeviceRepository


class SQLAlchemyDeviceRepository:
    """SQLAlchemy-backed implementation of DeviceRepository Protocol."""
    
    def __init__(self, session: Session):
        self.session = session

    def add_device(self, device_id: str, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a device to the database."""
        device_row = DeviceRow(
            device_id=device_id,
            name=device_data["name"],
            device_type=device_data["device_type"],
            ip_address=device_data["ip_address"],
            status=device_data["status"]
        )
        self.session.add(device_row)
        self.session.flush()
        return self._row_to_dict(device_row)

    def list_devices(self) -> List[Dict[str, Any]]:
        """Return a list of all devices from the database."""
        stmt = select(DeviceRow)
        devices = self.session.execute(stmt).scalars().all()
        return [self._row_to_dict(device) for device in devices]

    def get_device(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Get a device by ID from the database."""
        stmt = select(DeviceRow).where(DeviceRow.device_id == device_id)
        device = self.session.execute(stmt).scalar_one_or_none()
        if device:
            return self._row_to_dict(device)
        return None

    def update_status(self, device_id: str, status: str) -> Dict[str, Any]:
        """Update device status in the database."""
        stmt = select(DeviceRow).where(DeviceRow.device_id == device_id)
        device = self.session.execute(stmt).scalar_one_or_none()
        if device:
            device.status = status
            self.session.flush()
            return self._row_to_dict(device)
        return None

    def save_alert(self, alert_data: Dict[str, Any]) -> None:
        """Save an alert to the database."""
        alert_row = AlertRow(
            id=str(uuid.uuid4()),
            device_id=alert_data["device_id"],
            message=alert_data["message"],
            timestamp=alert_data["timestamp"]
        )
        self.session.add(alert_row)
        self.session.flush()

    def list_alerts(self) -> List[Dict[str, Any]]:
        """Return a list of all alerts from the database."""
        stmt = select(AlertRow)
        alerts = self.session.execute(stmt).scalars().all()
        return [self._alert_row_to_dict(alert) for alert in alerts]

    @staticmethod
    def _row_to_dict(device_row: DeviceRow) -> Dict[str, Any]:
        """Convert a DeviceRow to a dictionary."""
        return {
            "device_id": device_row.device_id,
            "name": device_row.name,
            "device_type": device_row.device_type,
            "ip_address": device_row.ip_address,
            "status": device_row.status
        }

    @staticmethod
    def _alert_row_to_dict(alert_row: AlertRow) -> Dict[str, Any]:
        """Convert an AlertRow to a dictionary."""
        return {
            "device_id": alert_row.device_id,
            "message": alert_row.message,
            "timestamp": alert_row.timestamp
        }
