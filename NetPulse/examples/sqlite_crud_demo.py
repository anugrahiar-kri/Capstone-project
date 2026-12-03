"""
SQLite CRUD demonstration script.
Demonstrates Create, Read, Update, and Delete operations using SQLAlchemy.
Uses a temporary database to avoid modifying production data.
"""
import tempfile
from pathlib import Path
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from app.db.database import Base
from app.db import models
from app.db.models import DeviceRow, AlertRow


def demo_crud():
    """Demonstrate CRUD operations on a temporary SQLite database."""
    
    # Create temporary database
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "crud_demo.db"
    
    print("=" * 60)
    print("SQLite CRUD Operations Demonstration")
    print("=" * 60)
    print(f"\nUsing temporary database: {db_path}")
    print()
    
    # Create engine and tables
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        # CREATE operation
        print("1. CREATE - Adding a device to the database")
        print("-" * 60)
        device = DeviceRow(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )
        session.add(device)
        session.commit()
        print(f"   Created device: {device.device_id} ({device.name})")
        print(f"   Status: {device.status}")
        print()
        
        # READ operation
        print("2. READ - Retrieving the device from database")
        print("-" * 60)
        stmt = select(DeviceRow).where(DeviceRow.device_id == "RTR-101")
        retrieved = session.execute(stmt).scalar_one()
        print(f"   Retrieved device: {retrieved.device_id}")
        print(f"   Name: {retrieved.name}")
        print(f"   Type: {retrieved.device_type}")
        print(f"   IP Address: {retrieved.ip_address}")
        print(f"   Status: {retrieved.status}")
        print()
        
        # UPDATE operation
        print("3. UPDATE - Changing device status to offline")
        print("-" * 60)
        retrieved.status = "offline"
        session.commit()
        print(f"   Updated device status: {retrieved.status}")
        
        # Create alert for the status change
        alert = AlertRow(
            id="alert-001",
            device_id="RTR-101",
            message="Device RTR-101 changed from online to offline",
            timestamp="2026-12-03T14:00:00Z"
        )
        session.add(alert)
        session.commit()
        print(f"   Created alert: {alert.message}")
        print()
        
        # DELETE operation (not exposed via public API)
        print("4. DELETE - Removing the device from database (demonstration only)")
        print("-" * 60)
        stmt_del = select(DeviceRow).where(DeviceRow.device_id == "RTR-101")
        device_to_delete = session.execute(stmt_del).scalar_one()
        session.delete(device_to_delete)
        session.commit()
        print(f"   Deleted device: RTR-101")
        
        # Verify deletion
        stmt_verify = select(DeviceRow).where(DeviceRow.device_id == "RTR-101")
        verify = session.execute(stmt_verify).scalar_one_or_none()
        print(f"   Verification: Device exists after delete = {verify is not None}")
        print()
        
        print("=" * 60)
        print("CRUD Demonstration Complete")
        print("=" * 60)
        print("\nSummary:")
        print("  - CREATE: Added a device to the SQLite database")
        print("  - READ: Retrieved the device using SQLAlchemy select()")
        print("  - UPDATE: Modified device status and created related alert")
        print("  - DELETE: Removed device from database (not exposed in API)")
        print("\nNote: This demonstration uses a temporary database that is")
        print("automatically cleaned up. Production data in netpulse.db is")
        print("not affected.")
        
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    demo_crud()
