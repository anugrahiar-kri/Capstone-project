"""
Seed script for NetPulse devices.
Creates 15 repeatable demo device records if they don't already exist.
"""

from sqlalchemy.orm import sessionmaker

from app.db.database import engine
from app.db.models import DeviceRow

# 15 device seed dataset
SEED_DEVICES = [
    {"device_id": "Cisco-Core-Router-01", "name": "Cisco-Core-Router-01", "device_type": "router", "ip_address": "192.168.60.11", "status": "online"},
    {"device_id": "Branch-Router-02", "name": "Branch-Router-02", "device_type": "router", "ip_address": "192.168.60.12", "status": "offline"},
    {"device_id": "Office-Router-03", "name": "Office-Router-03", "device_type": "router", "ip_address": "192.168.60.13", "status": "online"},
    {"device_id": "Edge-Router-04", "name": "Edge-Router-04", "device_type": "router", "ip_address": "192.168.60.14", "status": "online"},
    {"device_id": "Lab-Router-05", "name": "Lab-Router-05", "device_type": "router", "ip_address": "192.168.60.15", "status": "offline"},
    {"device_id": "Cisco-Edge-Switch-01", "name": "Cisco-Edge-Switch-01", "device_type": "switch", "ip_address": "10.20.60.21", "status": "online"},
    {"device_id": "Floor-Switch-02", "name": "Floor-Switch-02", "device_type": "switch", "ip_address": "10.20.60.22", "status": "online"},
    {"device_id": "Branch-Switch-03", "name": "Branch-Switch-03", "device_type": "switch", "ip_address": "10.20.60.23", "status": "offline"},
    {"device_id": "Lab-Switch-04", "name": "Lab-Switch-04", "device_type": "switch", "ip_address": "10.20.60.24", "status": "online"},
    {"device_id": "Access-Switch-05", "name": "Access-Switch-05", "device_type": "switch", "ip_address": "10.20.60.25", "status": "online"},
    {"device_id": "App-Server-01", "name": "App-Server-01", "device_type": "server", "ip_address": "172.16.60.31", "status": "online"},
    {"device_id": "Database-Server-02", "name": "Database-Server-02", "device_type": "server", "ip_address": "172.16.60.32", "status": "online"},
    {"device_id": "Backup-Server-03", "name": "Backup-Server-03", "device_type": "server", "ip_address": "172.16.60.33", "status": "offline"},
    {"device_id": "File-Server-04", "name": "File-Server-04", "device_type": "server", "ip_address": "172.16.60.34", "status": "online"},
    {"device_id": "Monitoring-Server-05", "name": "Monitoring-Server-05", "device_type": "server", "ip_address": "172.16.60.35", "status": "online"},
]


def seed_devices():
    """Seed the database with demo devices (idempotent)."""
    Session = sessionmaker(bind=engine)
    session = Session()
    
    inserted_count = 0
    skipped_count = 0
    
    try:
        for device_data in SEED_DEVICES:
            # Check if device already exists by device_id
            existing = session.query(DeviceRow).filter(DeviceRow.device_id == device_data["device_id"]).first()
            
            if existing:
                skipped_count += 1
            else:
                # Create new device
                device_row = DeviceRow(
                    device_id=device_data["device_id"],
                    name=device_data["name"],
                    device_type=device_data["device_type"],
                    ip_address=device_data["ip_address"],
                    status=device_data["status"],
                )
                session.add(device_row)
                inserted_count += 1
        
        session.commit()
        
        # Count total devices
        total_count = session.query(DeviceRow).count()
        print(f"Seed result: {inserted_count} inserted, {skipped_count} skipped, {total_count} total")
        
    finally:
        session.close()


if __name__ == "__main__":
    seed_devices()
