from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.models import DeviceResponse
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


def get_device_service(
    session: Annotated[Session, Depends(get_session, scope="function")],
) -> DeviceService:
    return DeviceService(SQLAlchemyDeviceRepository(session))


def get_probe_device(
    device_id: str, service: Annotated[DeviceService, Depends(get_device_service)]
) -> DeviceResponse:
    return service.get(device_id)
