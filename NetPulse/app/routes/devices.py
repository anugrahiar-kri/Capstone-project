from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.orm import Session
import structlog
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

logger = structlog.get_logger("app.routes")
router = APIRouter()


def get_device_service(session: Session = Depends(get_session)) -> DeviceService:
    """Dependency to get a DeviceService instance with database-backed repository."""
    repository = SQLAlchemyDeviceRepository(session)
    return DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=201)
def create_device(device: DeviceCreate, service: DeviceService = Depends(get_device_service)):
    """Register a new device."""
    logger.info("api_device_create_started", device_id=device.device_id)
    result = service.register(
        device.device_id,
        device.name,
        device.device_type,
        device.ip_address,
        device.status
    )
    logger.info("api_device_create_completed", device_id=device.device_id)
    return result


@router.get("/devices/summary", response_model=DeviceSummary)
def get_devices_summary(service: DeviceService = Depends(get_device_service)):
    """Get summary of all devices."""
    logger.info("api_summary_requested")
    result = service.get_device_summary()
    logger.info("api_summary_returned", total=result["total_devices"])
    return result


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    service: DeviceService = Depends(get_device_service),
    status: str | None = None,
    device_type: str | None = None,
    search: str | None = None,
    limit: int = 100,
    offset: int = 0
):
    """Get all devices with optional filtering and pagination.
    
    Query Parameters:
    - status: Filter by device status (online/offline)
    - device_type: Filter by device type (router/switch/server)
    - search: Search in device_id or name
    - limit: Maximum number of results (default: 100)
    - offset: Number of results to skip (default: 0)
    """
    logger.info("api_devices_list_requested", status=status, device_type=device_type, search=search)
    
    all_devices = service.list()
    
    # Apply filters
    filtered_devices = all_devices
    
    if status:
        filtered_devices = [d for d in filtered_devices if d["status"] == status]
        logger.debug("devices_filtered_by_status", status=status, count=len(filtered_devices))
    
    if device_type:
        filtered_devices = [d for d in filtered_devices if d["device_type"] == device_type]
        logger.debug("devices_filtered_by_type", device_type=device_type, count=len(filtered_devices))
    
    if search:
        search_lower = search.lower()
        filtered_devices = [
            d for d in filtered_devices
            if search_lower in d["device_id"].lower() or search_lower in d["name"].lower()
        ]
        logger.debug("devices_filtered_by_search", search=search, count=len(filtered_devices))
    
    # Apply pagination
    total_count = len(filtered_devices)
    paginated_devices = filtered_devices[offset:offset + limit]
    
    logger.info("api_devices_list_returned", total=total_count, returned=len(paginated_devices), offset=offset, limit=limit)
    return paginated_devices


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str, service: DeviceService = Depends(get_device_service)):
    """Get a device by ID."""
    logger.info("api_device_get_requested", device_id=device_id)
    device = service.get(device_id)
    logger.info("api_device_get_completed", device_id=device_id)
    return device


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(device_id: str, status_update: StatusUpdate, service: DeviceService = Depends(get_device_service)):
    """Update device status."""
    logger.info("api_device_status_update_requested", device_id=device_id, new_status=status_update.status)
    result = service.update_status(device_id, status_update.status)
    logger.info("api_device_status_update_completed", device_id=device_id)
    return result


@router.get("/devices/{device_id}/probe", response_model=ProbeResponse)
async def probe_device(device_id: str, service: DeviceService = Depends(get_device_service)):
    """Simulate a device probe check."""
    logger.info("api_device_probe_requested", device_id=device_id)
    # Verify device exists
    device = service.get(device_id)  # Raises DeviceNotFoundError if not found
    
    # Perform simulated probe
    result = await simulate_device_probe(device_id)
    logger.info("api_device_probe_completed", device_id=device_id)
    return result


@router.get("/alerts", response_model=list[AlertResponse])
def get_alerts(service: DeviceService = Depends(get_device_service)):
    """Get all alerts."""
    logger.info("api_alerts_requested")
    if isinstance(service.repository, SQLAlchemyDeviceRepository):
        alerts = service.repository.list_alerts()
        logger.info("api_alerts_returned", count=len(alerts))
        return alerts
    logger.warning("api_alerts_unsupported_repository")
    return []


@router.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}
