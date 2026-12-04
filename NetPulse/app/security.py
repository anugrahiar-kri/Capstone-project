"""Security utilities for JWT and password hashing (Capstone 9)"""
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import jwt
import os
import secrets
import structlog
import time

logger = structlog.get_logger("app.security")

# JWT Configuration
JWT_SECRET = os.getenv("JWT_SECRET_KEY") or secrets.token_urlsafe(32)
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Simple password hashing using werkzeug (from requirements)
try:
    from werkzeug.security import generate_password_hash, check_password_hash
except ImportError:
    # Fallback if werkzeug not available
    import hashlib
    
    def generate_password_hash(password: str) -> str:
        """Simple SHA256 hash (use werkzeug in production)."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def check_password_hash(hashed: str, password: str) -> bool:
        """Check SHA256 hash."""
        return hashed == hashlib.sha256(password.encode()).hexdigest()


def hash_password(password: str) -> str:
    """Hash a password using werkzeug or SHA256."""
    return generate_password_hash(password)


def verify_password(hashed_password: str, password: str) -> bool:
    """Verify a password against its hash."""
    try:
        return check_password_hash(hashed_password, password)
    except Exception as e:
        logger.warning("password_verification_error", error=str(e))
        return False


def create_access_token(username: str, role: str) -> str:
    """Create a JWT access token."""
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(hours=JWT_EXPIRATION_HOURS)
    
    payload = {
        "sub": username,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(expiry.timestamp())
    }
    
    try:
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
        logger.debug("token_created", username=username, role=role)
        return token
    except Exception as e:
        logger.error("token_creation_failed", error=str(e))
        raise


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        
        # Check expiration (jwt library also validates exp, but we'll be explicit)
        exp_timestamp = payload.get("exp")
        if exp_timestamp and exp_timestamp < int(datetime.now(timezone.utc).timestamp()):
            logger.warning("token_expired", username=payload.get("sub"))
            return None
        
        logger.debug("token_verified", username=payload.get("sub"))
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("token_expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning("invalid_token", error=str(e))
        return None
    except Exception as e:
        logger.error("token_verification_error", error=str(e))
        return None

