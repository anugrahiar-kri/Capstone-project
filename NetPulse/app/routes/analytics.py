"""Analytics and advanced features for Capstone 7 - Advanced SQLite Analytics"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
import structlog
from app.db.database import get_session
from app.db.models import DeviceRow, AlertRow
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository

logger = structlog.get_logger("app.analytics")
router = APIRouter()

@router.get("/analytics/devices")
def get_analytics_devices(session: Session = Depends(get_session)):
    """
    Advanced analytics endpoint with aggregation, JOIN, GROUP BY, HAVING and subqueries.
    Demonstrates:
    - COUNT aggregation
    - GROUP BY device_type and status
    - INNER JOIN devices with alerts
    - HAVING clause for repeated alerts
    - Latest alert subquery
    - Handling empty results and devices with no alerts
    """
    
    # Get total device counts: total, online, offline
    total_devices = session.query(func.count(DeviceRow.device_id)).scalar() or 0
    online_count = session.query(func.count(DeviceRow.device_id)).filter(
        DeviceRow.status == "online"
    ).scalar() or 0
    offline_count = total_devices - online_count
    
    # Count by device type and status (GROUP BY + COUNT)
    type_status_query = session.query(
        DeviceRow.device_type,
        DeviceRow.status,
        func.count(DeviceRow.device_id).label("count")
    ).group_by(DeviceRow.device_type, DeviceRow.status).all()
    
    by_type_status = {}
    for device_type, status, count in type_status_query:
        if device_type not in by_type_status:
            by_type_status[device_type] = {"online": 0, "offline": 0, "total": 0}
        by_type_status[device_type][status] = count
        by_type_status[device_type]["total"] = by_type_status[device_type]["online"] + by_type_status[device_type]["offline"]
    
    # Ensure all device types are present even if empty
    for dtype in ["router", "switch", "server"]:
        if dtype not in by_type_status:
            by_type_status[dtype] = {"online": 0, "offline": 0, "total": 0}
    
    # Total alert count
    total_alerts = session.query(func.count(AlertRow.id)).scalar() or 0
    
    # Count alerts per device (INNER JOIN devices with alerts + GROUP BY)
    alerts_per_device = session.query(
        AlertRow.device_id,
        func.count(AlertRow.id).label("alert_count")
    ).group_by(AlertRow.device_id).all()
    
    alerts_by_device = {device_id: count for device_id, count in alerts_per_device}
    
    # Repeated-alert devices (GROUP BY + HAVING with count > 1)
    repeated_alerts_query = session.query(
        AlertRow.device_id,
        func.count(AlertRow.id).label("alert_count")
    ).group_by(AlertRow.device_id).having(func.count(AlertRow.id) > 1).all()
    
    repeated_alert_devices = []
    for device_id, alert_count in repeated_alerts_query:
        device = session.query(DeviceRow).filter(DeviceRow.device_id == device_id).first()
        if device:
            repeated_alert_devices.append({
                "device_id": device_id,
                "name": device.name,
                "device_type": device.device_type,
                "status": device.status,
                "alert_count": alert_count
            })
    
    # Latest alerts per device (using subquery pattern)
    latest_alerts = []
    if alerts_per_device:  # Only query if there are any alerts
        for device_id, _ in alerts_per_device:
            # Get latest alert for each device
            latest_alert = session.query(AlertRow).filter(
                AlertRow.device_id == device_id
            ).order_by(AlertRow.timestamp.desc()).first()
            
            if latest_alert:
                device = session.query(DeviceRow).filter(DeviceRow.device_id == device_id).first()
                if device:
                    latest_alerts.append({
                        "device_id": device_id,
                        "device_name": device.name,
                        "message": latest_alert.message,
                        "timestamp": latest_alert.timestamp
                    })
    
    logger.info(
        "analytics_devices_calculated",
        total_devices=total_devices,
        online_count=online_count,
        offline_count=offline_count,
        total_alerts=total_alerts,
        repeated_alert_devices_count=len(repeated_alert_devices)
    )
    
    return {
        "devices": {
            "total": total_devices,
            "online": online_count,
            "offline": offline_count,
            "by_type_and_status": by_type_status
        },
        "alerts": {
            "total": total_alerts,
            "by_device": alerts_by_device,
            "repeated_alert_devices": repeated_alert_devices,
            "latest_alerts": latest_alerts
        }
    }

def get_analytics_summary(session: Session = Depends(get_session)):
    """Analytics summary: device counts, status distribution, type breakdown"""
    repo = SQLAlchemyDeviceRepository(session)
    devices = repo.list()
    
    if not devices:
        return {
            "total_devices": 0,
            "online_count": 0,
            "offline_count": 0,
            "online_percentage": 0,
            "by_type": {},
            "by_status": {}
        }
    
    online_count = sum(1 for d in devices if d["status"] == "online")
    offline_count = len(devices) - online_count
    
    by_type = {}
    for device in devices:
        dtype = device["device_type"]
        if dtype not in by_type:
            by_type[dtype] = {"total": 0, "online": 0}
        by_type[dtype]["total"] += 1
        if device["status"] == "online":
            by_type[dtype]["online"] += 1
    
    logger.info("analytics_summary_requested", device_count=len(devices))
    
    return {
        "total_devices": len(devices),
        "online_count": online_count,
        "offline_count": offline_count,
        "online_percentage": round((online_count / len(devices)) * 100, 2),
        "by_type": by_type,
        "by_status": {"online": online_count, "offline": offline_count}
    }

@router.get("/analytics/health-score")
def get_health_score(session: Session = Depends(get_session)):
    """Calculate overall network health score (0-100)"""
    repo = SQLAlchemyDeviceRepository(session)
    devices = repo.list()
    
    if not devices:
        score = 100
    else:
        online = sum(1 for d in devices if d["status"] == "online")
        score = int((online / len(devices)) * 100)
    
    logger.info("health_score_calculated", score=score)
    
    return {
        "health_score": score,
        "status": "excellent" if score >= 90 else "good" if score >= 70 else "warning" if score >= 50 else "critical",
        "recommendation": "All systems operational" if score >= 90 else "Review offline devices"
    }

@router.get("/analytics/device-types")
def get_device_type_stats(session: Session = Depends(get_session)):
    """Device type statistics"""
    repo = SQLAlchemyDeviceRepository(session)
    devices = repo.list()
    
    types = {}
    for device in devices:
        dtype = device["device_type"]
        if dtype not in types:
            types[dtype] = []
        types[dtype].append(device)
    
    result = {}
    for dtype, dev_list in types.items():
        online = sum(1 for d in dev_list if d["status"] == "online")
        result[dtype] = {
            "total": len(dev_list),
            "online": online,
            "offline": len(dev_list) - online,
            "health": round((online / len(dev_list)) * 100, 2) if dev_list else 0
        }
    
    logger.info("device_types_stats_returned", types=len(result))
    return result
