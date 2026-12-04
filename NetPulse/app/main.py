from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.routes.devices import router as devices_router
from app.routes.analytics import router as analytics_router
from app.routes.auth import router as auth_router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError
from app.db.database import engine, Base
from app.db import models  # Import models to register them
from app.logging_config import configure_logging
from app.middleware import RequestIDMiddleware
import structlog


# Configure structured logging
configure_logging()
logger = structlog.get_logger("app.main")

# Create all tables at startup
Base.metadata.create_all(bind=engine)
logger.info("database_initialized", message="SQLite database tables created")

app = FastAPI(title="NetPulse", description="Network Monitoring API")

# Add CORS middleware for dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add request ID middleware
app.add_middleware(RequestIDMiddleware)

# Include all routers
app.include_router(devices_router)
app.include_router(analytics_router)
app.include_router(auth_router)


@app.on_event("startup")
async def startup_event():
    """Log startup event."""
    logger.info("app_started", message="NetPulse application started")


@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown event."""
    logger.info("app_shutdown", message="NetPulse application shutting down")


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(request, exc: DeviceAlreadyExistsError):
    """Handle DeviceAlreadyExistsError with 409 status."""
    logger.warning(
        "device_conflict",
        error=str(exc),
        status_code=409
    )
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request, exc: DeviceNotFoundError):
    """Handle DeviceNotFoundError with 404 status."""
    logger.warning(
        "device_not_found",
        error=str(exc),
        status_code=404
    )
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    logger.info("health_check", status="healthy")
    return {"status": "healthy"}
