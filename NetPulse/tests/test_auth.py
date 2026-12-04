"""Tests for Capstone 9 - Authentication"""
import pytest
import tempfile
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.db.database import Base
from app.db.models import UserRow
from app.security import hash_password, verify_password, create_access_token, verify_token


@pytest.fixture
def auth_db():
    """Create a temporary SQLite database for auth testing."""
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "test_auth.db"
    
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )
    
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session, engine
    
    session.close()
    engine.dispose()


def test_password_hashing():
    """Test password hashing and verification."""
    password = "test_password_123"
    hashed = hash_password(password)
    
    assert hashed != password
    assert verify_password(hashed, password)
    assert not verify_password(hashed, "wrong_password")


def test_user_creation(auth_db):
    """Test creating a user in the database."""
    session, _ = auth_db
    
    user = UserRow(
        username="testuser",
        hashed_password=hash_password("testpass123"),
        role="viewer",
        is_active="1"
    )
    session.add(user)
    session.commit()
    
    retrieved = session.query(UserRow).filter(UserRow.username == "testuser").first()
    assert retrieved is not None
    assert retrieved.role == "viewer"
    assert verify_password(retrieved.hashed_password, "testpass123")


def test_user_uniqueness(auth_db):
    """Test that usernames are unique."""
    session, _ = auth_db
    
    user1 = UserRow(
        username="duplicate",
        hashed_password=hash_password("pass1"),
        role="admin",
        is_active="1"
    )
    session.add(user1)
    session.commit()
    
    # Try to create duplicate
    user2 = UserRow(
        username="duplicate",
        hashed_password=hash_password("pass2"),
        role="viewer",
        is_active="1"
    )
    session.add(user2)
    
    try:
        session.commit()
        assert False, "Should have raised IntegrityError for duplicate username"
    except Exception:
        session.rollback()
        # Expected - duplicate key violation


def test_jwt_token_creation():
    """Test JWT token creation."""
    token = create_access_token("testuser", "admin")
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 20


def test_jwt_token_verification():
    """Test JWT token verification."""
    username = "testuser"
    role = "admin"
    token = create_access_token(username, role)
    
    payload = verify_token(token)
    
    assert payload is not None
    assert payload["sub"] == username
    assert payload["role"] == role


def test_jwt_invalid_token():
    """Test verification of invalid token."""
    payload = verify_token("invalid.token.here")
    assert payload is None


def test_jwt_malformed_token():
    """Test verification of malformed token."""
    payload = verify_token("not_a_valid_jwt_format")
    assert payload is None


def test_admin_role(auth_db):
    """Test admin role user."""
    session, _ = auth_db
    
    admin = UserRow(
        username="admin",
        hashed_password=hash_password("admin_pass"),
        role="admin",
        is_active="1"
    )
    session.add(admin)
    session.commit()
    
    retrieved = session.query(UserRow).filter(UserRow.username == "admin").first()
    assert retrieved.role == "admin"


def test_viewer_role(auth_db):
    """Test viewer role user."""
    session, _ = auth_db
    
    viewer = UserRow(
        username="viewer",
        hashed_password=hash_password("viewer_pass"),
        role="viewer",
        is_active="1"
    )
    session.add(viewer)
    session.commit()
    
    retrieved = session.query(UserRow).filter(UserRow.username == "viewer").first()
    assert retrieved.role == "viewer"


def test_inactive_user(auth_db):
    """Test inactive user."""
    session, _ = auth_db
    
    inactive = UserRow(
        username="inactive_user",
        hashed_password=hash_password("pass"),
        role="viewer",
        is_active="0"
    )
    session.add(inactive)
    session.commit()
    
    retrieved = session.query(UserRow).filter(UserRow.username == "inactive_user").first()
    assert retrieved.is_active == "0"


def test_seed_users_requires_both_passwords(monkeypatch, auth_db):
    from scripts import seed_users

    session, engine = auth_db
    monkeypatch.setattr(seed_users, "engine", engine)
    monkeypatch.setattr(seed_users, "SessionLocal", sessionmaker(bind=engine))
    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", "test-admin-value")
    monkeypatch.delenv("DEMO_VIEWER_PASSWORD", raising=False)

    with pytest.raises(RuntimeError, match="DEMO_ADMIN_PASSWORD and DEMO_VIEWER_PASSWORD"):
        seed_users.seed_users()
    assert session.query(UserRow).count() == 0


def test_seed_users_uses_configured_passwords_and_is_idempotent(monkeypatch, auth_db):
    from scripts import seed_users

    session, engine = auth_db
    monkeypatch.setattr(seed_users, "engine", engine)
    monkeypatch.setattr(seed_users, "SessionLocal", sessionmaker(bind=engine))
    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", "test-admin-value")
    monkeypatch.setenv("DEMO_VIEWER_PASSWORD", "test-viewer-value")

    seed_users.seed_users()
    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", "different-value")
    seed_users.seed_users()

    users = {user.username: user for user in session.query(UserRow).all()}
    assert set(users) == {"admin", "viewer"}
    assert verify_password(users["admin"].hashed_password, "test-admin-value")
    assert verify_password(users["viewer"].hashed_password, "test-viewer-value")
