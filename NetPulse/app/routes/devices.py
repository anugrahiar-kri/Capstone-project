from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models import (
    DeviceCreate, StatusUpdate, DeviceResponse, AlertResponse,
    DeviceSummary, ProbeResponse
)
from app.services.device_service import (
    DeviceService,
    DeviceAlreadyExistsError,
    DeviceNotFoundError
)
from app.services.probe import simulate_device_probe
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.db.database import get_session

router = APIRouter()


def get_device_service(session: Session = Depends(get_session)) -> DeviceService:
    """Dependency to get a DeviceService instance with database-backed repository."""
    repository = SQLAlchemyDeviceRepository(session)
    return DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=201)
def create_device(device: DeviceCreate, service: DeviceService = Depends(get_device_service)):
    """Register a new device."""
    result = service.register(
        device.device_id,
        device.name,
        device.device_type,
        device.ip_address,
        device.status
    )
    return result


@router.get("/devices/summary", response_model=DeviceSummary)
def get_devices_summary(service: DeviceService = Depends(get_device_service)):
    """Get summary of all devices."""
    return service.get_device_summary()


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: DeviceService = Depends(get_device_service)):
    """Get all devices."""
    return service.list()


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str, service: DeviceService = Depends(get_device_service)):
    """Get a device by ID."""
    device = service.get(device_id)
    return device


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(device_id: str, status_update: StatusUpdate, service: DeviceService = Depends(get_device_service)):
    """Update device status."""
    return service.update_status(device_id, status_update.status)


@router.get("/devices/{device_id}/probe", response_model=ProbeResponse)
async def probe_device(device_id: str, service: DeviceService = Depends(get_device_service)):
    """Simulate a device probe check."""
    # Verify device exists
    device = service.get(device_id)  # Raises DeviceNotFoundError if not found
    
    # Perform simulated probe
    result = await simulate_device_probe(device_id)
    return result


@router.get("/alerts", response_model=list[AlertResponse])
def get_alerts(service: DeviceService = Depends(get_device_service)):
    """Get all alerts."""
    if isinstance(service.repository, SQLAlchemyDeviceRepository):
        return service.repository.list_alerts()
    return []


@router.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}
