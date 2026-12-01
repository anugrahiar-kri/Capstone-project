from fastapi import APIRouter, HTTPException
from app.models import DeviceCreate, StatusUpdate, DeviceResponse, AlertResponse
from app.services.device_service import (
    DeviceService,
    DeviceAlreadyExistsError,
    DeviceNotFoundError
)
from app.repositories.device_repository import InMemoryDeviceRepository

router = APIRouter()

# Shared repository instance
repository = InMemoryDeviceRepository()
service = DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=201)
def create_device(device: DeviceCreate):
    """Register a new device."""
    try:
        result = service.register(
            device.device_id,
            device.name,
            device.device_type,
            device.ip_address,
            device.status
        )
        return result
    except DeviceAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices():
    """Get all devices."""
    return service.list()


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str):
    """Get a device by ID."""
    try:
        return service.get(device_id)
    except DeviceNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(device_id: str, status_update: StatusUpdate):
    """Update device status."""
    try:
        return service.update_status(device_id, status_update.status)
    except DeviceNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/alerts", response_model=list[AlertResponse])
def get_alerts():
    """Get all alerts."""
    return repository.list_alerts()


@router.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}
