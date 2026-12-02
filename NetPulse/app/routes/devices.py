from fastapi import APIRouter, HTTPException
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
from app.repositories.device_repository import InMemoryDeviceRepository

router = APIRouter()

# Shared repository instance
repository = InMemoryDeviceRepository()
service = DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=201)
def create_device(device: DeviceCreate):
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
def get_devices_summary():
    """Get summary of all devices."""
    return service.get_device_summary()


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices():
    """Get all devices."""
    return service.list()


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str):
    """Get a device by ID."""
    device = service.get(device_id)
    return device


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(device_id: str, status_update: StatusUpdate):
    """Update device status."""
    return service.update_status(device_id, status_update.status)


@router.get("/devices/{device_id}/probe", response_model=ProbeResponse)
async def probe_device(device_id: str):
    """Simulate a device probe check."""
    # Verify device exists
    device = service.get(device_id)  # Raises DeviceNotFoundError if not found
    
    # Perform simulated probe
    result = await simulate_device_probe(device_id)
    return result


@router.get("/alerts", response_model=list[AlertResponse])
def get_alerts():
    """Get all alerts."""
    return repository.list_alerts()


@router.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}
