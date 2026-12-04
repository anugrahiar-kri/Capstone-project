from typing import Annotated

import structlog
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.db.models import AlertRow, DeviceRow
from app.models import AlertPerDevice, AnalyticsResponse, DeviceTypeAnalytics, DeviceTypeCount, LatestAlert
from sqlalchemy import func

router = APIRouter()
logger = structlog.get_logger()


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/analytics/devices", response_model=AnalyticsResponse)
def get_device_analytics(db: Annotated[Session, Depends(get_db)]) -> AnalyticsResponse:
    """Get comprehensive device and alert analytics."""
    
    # Get device counts
    total_devices = db.query(func.count(DeviceRow.device_id)).scalar() or 0
    online_count = db.query(func.count(DeviceRow.device_id)).filter(DeviceRow.status == "online").scalar() or 0
    offline_count = db.query(func.count(DeviceRow.device_id)).filter(DeviceRow.status == "offline").scalar() or 0
    
    # Get counts by device type and status
    type_status_counts = db.query(
        DeviceRow.device_type,
        DeviceRow.status,
        func.count(DeviceRow.device_id).label("count")
    ).group_by(DeviceRow.device_type, DeviceRow.status).all()
    
    # Build devices_by_type structure
    type_counts = {
        "router": {"online": 0, "offline": 0},
        "switch": {"online": 0, "offline": 0},
        "server": {"online": 0, "offline": 0},
    }
    
    for device_type, status, count in type_status_counts:
        if device_type in type_counts:
            type_counts[device_type][status] = count
    
    # Get alert counts
    total_alerts = db.query(func.count(AlertRow.id)).scalar() or 0
    
    alert_counts = db.query(
        AlertRow.device_id,
        func.count(AlertRow.id).label("alert_count")
    ).group_by(AlertRow.device_id).all()
    
    alert_counts_per_device = [
        AlertPerDevice(device_id=device_id, alert_count=alert_count)
        for device_id, alert_count in alert_counts
    ]
    
    # Get repeated alert devices (more than 1 alert)
    repeated_alert_devices = [
        device_id for device_id, alert_count in alert_counts
        if alert_count > 1
    ]
    
    # Get latest 5 alerts
    latest_alerts_rows = db.query(AlertRow).order_by(AlertRow.timestamp.desc()).limit(5).all()
    latest_alerts = [
        LatestAlert(
            device_id=alert.device_id,
            alert_message=alert.message,
            timestamp=alert.timestamp.replace(tzinfo=None)
        )
        for alert in reversed(latest_alerts_rows)
    ]
    
    devices_by_type = DeviceTypeAnalytics(
        router=DeviceTypeCount(**type_counts["router"]),
        switch=DeviceTypeCount(**type_counts["switch"]),
        server=DeviceTypeCount(**type_counts["server"]),
    )
    
    return AnalyticsResponse(
        total_devices=total_devices,
        online_count=online_count,
        offline_count=offline_count,
        devices_by_type=devices_by_type,
        total_alerts=total_alerts,
        alert_counts_per_device=alert_counts_per_device,
        repeated_alert_devices=repeated_alert_devices,
        latest_alerts=latest_alerts,
    )
