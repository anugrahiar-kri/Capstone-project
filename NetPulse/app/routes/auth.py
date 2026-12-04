"""Authentication & Security for Capstone 9"""
from fastapi import APIRouter, HTTPException, Depends, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.database import get_session
from app.db.models import UserRow
from app.security import hash_password, verify_password, create_access_token, verify_token
import structlog

logger = structlog.get_logger("app.auth")
router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int


class UserResponse(BaseModel):
    username: str
    role: str
    is_active: bool


@router.post("/auth/login", response_model=TokenResponse)
def login(request: LoginRequest, session: Session = Depends(get_session)):
    """Authenticate user and return JWT token."""
    # Find user in database
    user = session.query(UserRow).filter(UserRow.username == request.username).first()
    
    if not user or not verify_password(user.hashed_password, request.password):
        logger.warning("login_failed", username=request.username, reason="invalid_credentials")
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    if user.is_active != "1":
        logger.warning("login_failed", username=request.username, reason="inactive_user")
        raise HTTPException(status_code=401, detail="User account is inactive")
    
    # Create JWT token
    token = create_access_token(user.username, user.role)
    logger.info("login_successful", username=user.username, role=user.role)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 86400  # 24 hours in seconds
    }


@router.get("/auth/me")
def get_current_user(authorization: str = Header(None), session: Session = Depends(get_session)):
    """Get current authenticated user profile."""
    if not authorization or not authorization.startswith("Bearer "):
        logger.warning("auth_failed", reason="missing_token")
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    token = authorization.split(" ")[1]
    payload = verify_token(token)
    
    if not payload:
        logger.warning("auth_failed", reason="invalid_token")
        raise HTTPException(status_code=401, detail="Invalid token")
    
    username = payload.get("sub")
    user = session.query(UserRow).filter(UserRow.username == username).first()
    
    if not user:
        logger.warning("auth_failed", username=username, reason="user_not_found")
        raise HTTPException(status_code=401, detail="User not found")
    
    return {
        "username": user.username,
        "role": user.role,
        "is_active": user.is_active == "1"
    }


@router.get("/auth/verify")
def verify_jwt_token(token: str):
    """Verify JWT token validity."""
    payload = verify_token(token)
    
    if not payload:
        logger.warning("token_verification_failed", reason="invalid_or_expired")
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    return {
        "valid": True,
        "username": payload.get("sub"),
        "role": payload.get("role"),
        "issued_at": payload.get("iat"),
        "expires_at": payload.get("exp")
    }


@router.post("/auth/refresh")
def refresh_access_token(token: str, session: Session = Depends(get_session)):
    """Refresh JWT token."""
    payload = verify_token(token)
    
    if not payload:
        logger.warning("refresh_failed", reason="invalid_token")
        raise HTTPException(status_code=401, detail="Invalid token")
    
    username = payload.get("sub")
    user = session.query(UserRow).filter(UserRow.username == username).first()
    
    if not user or user.is_active != "1":
        logger.warning("refresh_failed", username=username, reason="user_inactive_or_deleted")
        raise HTTPException(status_code=401, detail="User not found or inactive")
    
    new_token = create_access_token(user.username, user.role)
    logger.info("token_refreshed", username=username)
    
    return {
        "access_token": new_token,
        "token_type": "bearer",
        "expires_in": 86400
    }

