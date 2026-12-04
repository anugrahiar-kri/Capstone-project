from app.models import AlertResponse, DeviceResponse, DeviceStatus, DeviceType
from app.repositories.contracts import DeviceRepository as DeviceRepository


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        self._devices[device.device_id] = device.model_copy(deep=True)
        return device.model_copy(deep=True)

    def list_devices(
        self,
        status: DeviceStatus | None = None,
        device_type: DeviceType | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[DeviceResponse]:
        devices = [device.model_copy(deep=True) for device in self._devices.values()]
        
        if status:
            devices = [d for d in devices if d.status == status]
        if device_type:
            devices = [d for d in devices if d.device_type == device_type]
        if search:
            search_lower = search.lower()
            devices = [
                d for d in devices
                if search_lower in d.device_id.lower()
                or search_lower in d.name.lower()
                or search_lower in str(d.ip_address).lower()
            ]
        
        if offset:
            devices = devices[offset:]
        if limit:
            devices = devices[:limit]
        
        return devices

    def get_device(self, device_id: str) -> DeviceResponse | None:
        device = self._devices.get(device_id)
        return device.model_copy(deep=True) if device is not None else None

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        device = self._devices[device_id]
        device.status = status
        return device.model_copy(deep=True)

    def save_alert(self, alert: AlertResponse) -> None:
        self._alerts.append(alert.model_copy(deep=True))

    def list_alerts(self) -> list[AlertResponse]:
        return [alert.model_copy(deep=True) for alert in self._alerts]
