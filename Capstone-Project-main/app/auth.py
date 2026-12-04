import os
import secrets
import threading
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

router = APIRouter(prefix="/auth", tags=["authentication"])
COOKIE_NAME = "netpulse_session"
SESSION_SECONDS = 8 * 60 * 60
ALLOWED_ORIGINS = {
    "http://127.0.0.1:8080",
    "http://localhost:8080",
    "http://127.0.0.1:5173",
    "http://localhost:5173",
}
_sessions: dict[str, float] = {}
_lock = threading.Lock()


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=128)
    password: str = Field(min_length=1, max_length=256)


def check_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    if origin and origin not in ALLOWED_ORIGINS and origin != str(request.base_url).rstrip("/"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Origin not allowed")


def require_login(request: Request) -> None:
    check_origin(request)
    token = request.cookies.get(COOKIE_NAME)
    with _lock:
        expiry = _sessions.get(token) if token else None
        if expiry is not None and expiry <= time.monotonic():
            del _sessions[token]
            expiry = None
    if expiry is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Login required")


@router.post("/login")
def login(credentials: LoginRequest, request: Request, response: Response) -> dict[str, str]:
    check_origin(request)
    username = os.environ.get("NETPULSE_USERNAME")
    password = os.environ.get("NETPULSE_PASSWORD")
    if not username or not password:
        raise HTTPException(status_code=503, detail="Login is not configured in the local .env")

    username_matches = secrets.compare_digest(credentials.username.encode(), username.encode())
    password_matches = secrets.compare_digest(credentials.password.encode(), password.encode())
    if not (username_matches and password_matches):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    now = time.monotonic()
    with _lock:
        for expired in [key for key, expiry in _sessions.items() if expiry <= now]:
            del _sessions[expired]
        _sessions[token] = now + SESSION_SECONDS
    response.set_cookie(
        COOKIE_NAME, token, max_age=SESSION_SECONDS, httponly=True, samesite="strict", path="/"
    )
    return {"username": username}


@router.get("/session")
def session(request: Request) -> dict[str, str]:
    require_login(request)
    return {"username": os.environ["NETPULSE_USERNAME"]}


@router.post("/logout")
def logout(request: Request, response: Response) -> dict[str, str]:
    check_origin(request)
    token = request.cookies.get(COOKIE_NAME)
    with _lock:
        if token:
            _sessions.pop(token, None)
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, samesite="strict")
    return {"status": "logged out"}
