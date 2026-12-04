"""Authentication & Security for Capstone 9"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import jwt
from datetime import datetime, timedelta
import structlog

logger = structlog.get_logger("app.auth")
router = APIRouter()

SECRET_KEY = "netpulse-secret-key-change-in-production"
ALGORITHM = "HS256"

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

class User(BaseModel):
    username: str
    role: str

# Simple in-memory user store (replace with database in production)
USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "monitor": {"password": "monitor123", "role": "viewer"}
}

@router.post("/auth/login", response_model=TokenResponse)
def login(request: LoginRequest):
    """Authenticate user and return JWT token"""
    if request.username not in USERS:
        logger.warning("login_failed_user_not_found", username=request.username)
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user = USERS[request.username]
    if user["password"] != request.password:
        logger.warning("login_failed_invalid_password", username=request.username)
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create JWT token
    expires = datetime.utcnow() + timedelta(hours=24)
    payload = {
        "sub": request.username,
        "role": user["role"],
        "exp": expires
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    logger.info("login_successful", username=request.username, role=user["role"])
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": 86400
    }

@router.get("/auth/verify")
def verify_token(token: str):
    """Verify JWT token validity"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        role = payload.get("role")
        
        logger.info("token_verified", username=username, role=role)
        return {"valid": True, "username": username, "role": role}
    except jwt.ExpiredSignatureError:
        logger.warning("token_expired")
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        logger.warning("token_invalid")
        raise HTTPException(status_code=401, detail="Invalid token")

@router.post("/auth/refresh")
def refresh_token(token: str):
    """Refresh JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        role = payload.get("role")
        
        # Create new token
        expires = datetime.utcnow() + timedelta(hours=24)
        new_payload = {
            "sub": username,
            "role": role,
            "exp": expires
        }
        new_token = jwt.encode(new_payload, SECRET_KEY, algorithm=ALGORITHM)
        
        logger.info("token_refreshed", username=username)
        return {
            "access_token": new_token,
            "token_type": "bearer",
            "expires_in": 86400
        }
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/auth/users")
def list_users(token: str):
    """List all users (admin only)"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")
        
        users = [{"username": u, "role": USERS[u]["role"]} for u in USERS]
        logger.info("users_listed", count=len(users))
        return {"users": users}
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
