"""Seed demo users for Capstone 9 authentication"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.database import Base
from app.db.models import UserRow
from app.security import hash_password
import structlog

load_dotenv()
logger = structlog.get_logger("seed_users")

DATABASE_URL = "sqlite:///./netpulse.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def seed_users():
    """Seed demo users (idempotent - safe to run multiple times)."""
    passwords = {
        "admin": os.getenv("DEMO_ADMIN_PASSWORD"),
        "viewer": os.getenv("DEMO_VIEWER_PASSWORD"),
    }
    if not all(password and password.strip() for password in passwords.values()):
        raise RuntimeError("Set DEMO_ADMIN_PASSWORD and DEMO_VIEWER_PASSWORD in the environment or local .env.")

    demo_users = [
        {"username": "admin", "password": passwords["admin"], "role": "admin"},
        {"username": "viewer", "password": passwords["viewer"], "role": "viewer"},
    ]
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    
    print("\n" + "="*70)
    print("SEEDING NETPULSE DATABASE WITH DEMO USERS")
    print("="*70 + "\n")
    
    created_count = 0
    existing_count = 0
    
    for user_data in demo_users:
        existing_user = session.query(UserRow).filter(
            UserRow.username == user_data["username"]
        ).first()
        
        if existing_user:
            existing_count += 1
            status = "EXISTS"
            print(f"[{status}] {user_data['username']:<10} - Role: {user_data['role']}")
        else:
            new_user = UserRow(
                username=user_data["username"],
                hashed_password=hash_password(user_data["password"]),
                role=user_data["role"],
                is_active="1"
            )
            session.add(new_user)
            created_count += 1
            status = "CREATED"
            print(f"[{status}] {user_data['username']:<10} - Role: {user_data['role']}")
    
    session.commit()
    
    total_users = session.query(UserRow).count()
    
    print("\n" + "="*70)
    print("SEEDING COMPLETE")
    print(f"  Created:  {created_count} new users")
    print(f"  Existing: {existing_count} users")
    print(f"  Total:    {total_users} users in database")
    print("="*70 + "\n")
    
    session.close()


if __name__ == "__main__":
    seed_users()
