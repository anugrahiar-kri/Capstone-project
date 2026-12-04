"""
Seed script for NetPulse alerts.
Creates demo alert records for testing analytics (idempotent).
"""

from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import sessionmaker

from app.db.database import engine
from app.db.models import AlertRow

# Demo alerts - use existing device IDs
SEED_ALERTS = [
    {
        "device_id": "Branch-Router-02",
        "message": "Device went offline unexpectedly",
        "timestamp": datetime.now(timezone.utc) - timedelta(hours=5),
    },
    {
        "device_id": "Branch-Router-02",
        "message": "Connection lost to Branch-Router-02",
        "timestamp": datetime.now(timezone.utc) - timedelta(hours=4),
    },
    {
        "device_id": "Lab-Router-05",
        "message": "Device unreachable",
        "timestamp": datetime.now(timezone.utc) - timedelta(hours=3),
    },
    {
        "device_id": "Branch-Switch-03",
        "message": "Switch offline - no response to ping",
        "timestamp": datetime.now(timezone.utc) - timedelta(hours=2),
    },
    {
        "device_id": "Backup-Server-03",
        "message": "Server down - critical service unavailable",
        "timestamp": datetime.now(timezone.utc) - timedelta(hours=1),
    },
]


def seed_alerts():
    """Seed the database with demo alerts (idempotent)."""
    Session = sessionmaker(bind=engine)
    session = Session()
    
    inserted_count = 0
    skipped_count = 0
    
    try:
        for alert_data in SEED_ALERTS:
            # Check if this exact alert already exists (device_id + message)
            existing = (
                session.query(AlertRow)
                .filter(
                    AlertRow.device_id == alert_data["device_id"],
                    AlertRow.message == alert_data["message"],
                )
                .first()
            )
            
            if existing:
                skipped_count += 1
            else:
                alert_row = AlertRow(
                    device_id=alert_data["device_id"],
                    message=alert_data["message"],
                    timestamp=alert_data["timestamp"],
                )
                session.add(alert_row)
                inserted_count += 1
        
        session.commit()
        
        # Count total alerts
        total_count = session.query(AlertRow).count()
        print(f"Seed result: {inserted_count} inserted, {skipped_count} skipped, {total_count} total alerts")
        
    finally:
        session.close()


if __name__ == "__main__":
    seed_alerts()
