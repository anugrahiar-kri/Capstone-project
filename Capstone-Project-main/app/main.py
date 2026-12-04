import re
import time
import uuid
from contextlib import asynccontextmanager

import structlog
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

from app.db import models
from app.auth import ALLOWED_ORIGINS, require_login, router as auth_router
from app.db.database import Base, engine
from app.logging_config import configure_logging
from app.routes.devices import router
from app.routes.analytics import router as analytics_router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError

# Configure logging at startup
configure_logging()
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NetPulse", description="Persistent device monitoring exercise", lifespan=lifespan)

# Add CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(ALLOWED_ORIGINS),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Middleware to add request ID tracing and measure request duration."""
    # Clear context variables at request start
    structlog.contextvars.clear_contextvars()
    
    # Read or generate request ID
    request_id = request.headers.get("X-Request-ID", "").strip()
    
    # Validate request ID: safe characters only (1-64 chars)
    if request_id:
        if not (1 <= len(request_id) <= 64 and re.match(r"^[a-zA-Z0-9_-]+$", request_id)):
            # Invalid format; generate a new one
            request_id = uuid.uuid4().hex
    else:
        # No header provided; generate one
        request_id = uuid.uuid4().hex
    
    # Bind request ID to structlog context
    structlog.contextvars.bind_contextvars(request_id=request_id)
    
    # Measure request duration
    start_time = time.perf_counter()
    response = None
    
    try:
        response = await call_next(request)
        return response
    finally:
        # Calculate duration in milliseconds
        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        
        # Get path without query string
        path = request.url.path
        
        # Get status code
        status_code = response.status_code if response else 500
        
        # Emit request completion event
        logger.info(
            "request_completed",
            method=request.method,
            path=path,
            status_code=status_code,
            duration_ms=duration_ms,
        )
        
        # Add request ID to response header
        if response:
            response.headers["X-Request-ID"] = request_id


app.include_router(auth_router)
app.include_router(router, dependencies=[Depends(require_login)])
app.include_router(analytics_router, dependencies=[Depends(require_login)])


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(
    request: Request, exc: DeviceAlreadyExistsError
) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(
    request: Request, exc: DeviceNotFoundError
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")
