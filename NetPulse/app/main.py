from fastapi import FastAPI
from fastapi.responses import JSONResponse
from app.routes.devices import router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError
from app.db.database import engine, Base
from app.db import models  # Import models to register them


# Create all tables at startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="NetPulse", description="Network Monitoring API")

app.include_router(router)


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(request, exc: DeviceAlreadyExistsError):
    """Handle DeviceAlreadyExistsError with 409 status."""
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request, exc: DeviceNotFoundError):
    """Handle DeviceNotFoundError with 404 status."""
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )
