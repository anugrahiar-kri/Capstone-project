"""
Seed script for NetPulse application.
Creates 15 idempotent demo devices with various statuses and types.
Idempotent: Safe to run multiple times - won't create duplicates.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService

# Demo devices data: 15 devices across 3 types and 2 statuses
DEMO_DEVICES = [
    # Routers (5 total)
    {"device_id": "RTR-001", "name": "Main Gateway Router", "device_type": "router", "ip_address": "192.168.1.1", "status": "online"},
    {"device_id": "RTR-002", "name": "Backup Router", "device_type": "router", "ip_address": "192.168.1.2", "status": "online"},
    {"device_id": "RTR-003", "name": "Branch Router A", "device_type": "router", "ip_address": "10.0.1.1", "status": "online"},
    {"device_id": "RTR-004", "name": "Branch Router B", "device_type": "router", "ip_address": "10.0.2.1", "status": "offline"},
    {"device_id": "RTR-005", "name": "Edge Router", "device_type": "router", "ip_address": "172.16.1.1", "status": "online"},
    
    # Switches (5 total)
    {"device_id": "SW-001", "name": "Core Switch 1", "device_type": "switch", "ip_address": "192.168.0.10", "status": "online"},
    {"device_id": "SW-002", "name": "Core Switch 2", "device_type": "switch", "ip_address": "192.168.0.11", "status": "online"},
    {"device_id": "SW-003", "name": "Access Switch A", "device_type": "switch", "ip_address": "192.168.1.10", "status": "online"},
    {"device_id": "SW-004", "name": "Access Switch B", "device_type": "switch", "ip_address": "192.168.1.11", "status": "offline"},
    {"device_id": "SW-005", "name": "PoE Switch", "device_type": "switch", "ip_address": "192.168.2.1", "status": "online"},
    
    # Servers (5 total)
    {"device_id": "SRV-001", "name": "Web Server 1", "device_type": "server", "ip_address": "10.1.1.100", "status": "online"},
    {"device_id": "SRV-002", "name": "Web Server 2", "device_type": "server", "ip_address": "10.1.1.101", "status": "online"},
    {"device_id": "SRV-003", "name": "Database Server", "device_type": "server", "ip_address": "10.1.1.50", "status": "online"},
    {"device_id": "SRV-004", "name": "File Server", "device_type": "server", "ip_address": "10.1.1.51", "status": "offline"},
    {"device_id": "SRV-005", "name": "Backup Server", "device_type": "server", "ip_address": "10.1.1.52", "status": "online"},
]


def seed_devices():
    """Seed the database with demo devices (idempotent)."""
    session = SessionLocal()
    try:
        repository = SQLAlchemyDeviceRepository(session)
        service = DeviceService(repository)
        
        created_count = 0
        skipped_count = 0
        
        print("=" * 70)
        print("SEEDING NETPULSE DATABASE WITH 15 DEMO DEVICES")
        print("=" * 70)
        print()
        
        for device_data in DEMO_DEVICES:
            device_id = device_data["device_id"]
            
            # Check if device already exists (idempotent)
            existing = service.repository.get_device(device_id)
            
            if existing:
                status_symbol = "[ONLINE]" if existing.get("status") == "online" else "[OFFLINE]"
                print(f"[SKIP] {device_id:10} - {device_data['name']:30} {status_symbol}")
                skipped_count += 1
            else:
                try:
                    service.register(
                        device_id=device_data["device_id"],
                        name=device_data["name"],
                        device_type=device_data["device_type"],
                        ip_address=device_data["ip_address"],
                        status=device_data["status"]
                    )
                    status_symbol = "[ONLINE]" if device_data["status"] == "online" else "[OFFLINE]"
                    print(f"[OK]   {device_id:10} - {device_data['name']:30} {status_symbol}")
                    created_count += 1
                except Exception as e:
                    print(f"[ERR]  {device_id:10} - {str(e)}")
        
        print()
        print("=" * 70)
        print(f"SEEDING COMPLETE")
        print(f"  Created: {created_count} new devices")
        print(f"  Skipped: {skipped_count} existing devices")
        print(f"  Total:   {created_count + skipped_count} devices in database")
        print("=" * 70)
        print()
        
        # Print summary statistics
        all_devices = service.list()
        summary = service.get_device_summary()
        
        print("DEVICE SUMMARY:")
        print(f"  Total Devices:  {summary['total_devices']}")
        print(f"  Online:         {summary['online_count']}")
        print(f"  Offline:        {summary['offline_count']}")
        print(f"  Device Types:   {', '.join(summary['device_types'])}")
        print()
        
        # Print by type
        print("BREAKDOWN BY TYPE:")
        for device_type in summary['device_types']:
            count = sum(1 for d in all_devices if d["device_type"] == device_type)
            online = sum(1 for d in all_devices if d["device_type"] == device_type and d["status"] == "online")
            print(f"  {device_type.capitalize():10} - Total: {count}, Online: {online}, Offline: {count - online}")
        print()
        
    finally:
        session.close()


if __name__ == "__main__":
    seed_devices()
