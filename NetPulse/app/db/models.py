from sqlalchemy import Column, String, DateTime
from app.db.database import Base
from datetime import datetime


class DeviceRow(Base):
    """SQLAlchemy model for Device."""
    __tablename__ = "devices"

    device_id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    ip_address = Column(String, nullable=False)
    status = Column(String, nullable=False)


class AlertRow(Base):
    """SQLAlchemy model for Alert."""
    __tablename__ = "alerts"

    id = Column(String, primary_key=True, index=True)
    device_id = Column(String, nullable=False, index=True)
    message = Column(String, nullable=False)
    timestamp = Column(String, nullable=False)


class UserRow(Base):
    """SQLAlchemy model for User (Capstone 9)."""
    __tablename__ = "users"
    
    username = Column(String, primary_key=True, index=True, unique=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="viewer")  # admin or viewer
    is_active = Column(String, nullable=False, default="1")
    created_at = Column(String, nullable=False, default=lambda: datetime.utcnow().isoformat())

