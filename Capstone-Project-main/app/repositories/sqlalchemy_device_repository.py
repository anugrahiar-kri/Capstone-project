from datetime import timezone

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import AlertResponse, DeviceResponse, DeviceStatus, DeviceType


def to_device(row: DeviceRow) -> DeviceResponse:
    return DeviceResponse.model_validate({
        "device_id": row.device_id, "name": row.name, "device_type": row.device_type,
        "ip_address": row.ip_address, "status": row.status,
    })


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        self._session.add(DeviceRow(
            device_id=device.device_id, name=device.name, device_type=device.device_type,
            ip_address=str(device.ip_address), status=device.status,
        ))
        return device.model_copy(deep=True)

    def list_devices(
        self,
        status: DeviceStatus | None = None,
        device_type: DeviceType | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[DeviceResponse]:
        query = select(DeviceRow)
        
        conditions = []
        if status:
            conditions.append(DeviceRow.status == status)
        if device_type:
            conditions.append(DeviceRow.device_type == device_type)
        if search:
            search_pattern = f"%{search}%"
            conditions.append(
                or_(
                    DeviceRow.device_id.ilike(search_pattern),
                    DeviceRow.name.ilike(search_pattern),
                    DeviceRow.ip_address.ilike(search_pattern),
                )
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        if offset:
            query = query.offset(offset)
        if limit:
            query = query.limit(limit)
        
        rows = self._session.scalars(query)
        return [to_device(row) for row in rows]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        row = self._session.get(DeviceRow, device_id)
        return to_device(row) if row is not None else None

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        row = self._session.get(DeviceRow, device_id)
        if row is None:
            raise KeyError(device_id)
        row.status = status
        return to_device(row)

    def save_alert(self, alert: AlertResponse) -> None:
        self._session.add(AlertRow(
            device_id=alert.device_id, message=alert.message, timestamp=alert.timestamp,
        ))

    def list_alerts(self) -> list[AlertResponse]:
        rows = self._session.scalars(select(AlertRow).order_by(AlertRow.id))
        return [
            AlertResponse(
                device_id=row.device_id, message=row.message,
                timestamp=row.timestamp.replace(tzinfo=timezone.utc),
            )
            for row in rows
        ]
