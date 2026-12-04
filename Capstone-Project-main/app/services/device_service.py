from __future__ import annotations

import structlog

from app.events import create_offline_alert
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus, DeviceSummary, DeviceType
from app.repositories.contracts import DeviceRepository

logger = structlog.get_logger("app")


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self._repository = repository

    def register(self, device: DeviceCreate) -> DeviceResponse:
        logger.info("device_registration_requested", device_id=device.device_id)
        if self._repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(f"Device {device.device_id} already exists.")
        result = self._repository.add_device(DeviceResponse(**device.model_dump()))
        logger.info("device_registered", device_id=device.device_id)
        return result

    def list(
        self,
        status: DeviceStatus | None = None,
        device_type: DeviceType | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[DeviceResponse]:
        return self._repository.list_devices(
            status=status,
            device_type=device_type,
            search=search,
            limit=limit,
            offset=offset,
        )

    def get_device_summary(self) -> DeviceSummary:
        devices = self._repository.list_devices()
        counts = {"online": 0, "offline": 0}
        for device in devices:
            counts[device.status] += 1
        return DeviceSummary(
            total_devices=len(devices),
            online_count=counts["online"],
            offline_count=counts["offline"],
            device_types=sorted({device.device_type for device in devices}),
        )

    def get(self, device_id: str) -> DeviceResponse:
        device = self._repository.get_device(device_id)
        if device is None:
            logger.warning("device_not_found", device_id=device_id)
            raise DeviceNotFoundError(f"Device {device_id} not found.")
        return device

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        previous = self.get(device_id)
        device = self._repository.update_status(device_id, status)
        if previous.status == "online" and device.status == "offline":
            logger.info("device_status_changed", device_id=device_id, new_status=status)
            create_offline_alert(self._repository, device_id)
            logger.info("offline_alert_created", device_id=device_id)
        return device

    def list_alerts(self) -> list[AlertResponse]:
        return self._repository.list_alerts()
