"""Analytics and advanced features for Capstone 6-7"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import structlog
from app.db.database import get_session
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository

logger = structlog.get_logger("app.analytics")
router = APIRouter()

@router.get("/analytics/summary")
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
