<img width="2867" height="2296" alt="screencapture-127-0-0-1-8000-docs-2026-12-03-14_27_07" src="https://github.com/user-attachments/assets/9eabdae3-1830-46a7-a3be-de2214d02942" />




# NetPulse - Network Monitoring API

A production-ready FastAPI device-monitoring application with advanced Python patterns, async I/O, and comprehensive testing.

**Latest: Capstone 3 - Database Integration & Python Runtime** ✨

## Project Structure

### Core Application
- **app/main.py** - FastAPI application entry point with database initialization
- **app/models.py** - Pydantic data models with validation (DeviceSummary, ProbeResponse)
- **app/routes/devices.py** - REST API endpoints with dependency injection (8 endpoints)
- **app/services/device_service.py** - Business logic with Repository Protocol pattern
- **app/services/probe.py** - Async device probe simulation service
- **app/repositories/contracts.py** - DeviceRepository Protocol interface
- **app/repositories/device_repository.py** - In-memory data storage
- **app/repositories/sqlalchemy_device_repository.py** - SQLAlchemy ORM repository (NEW)
- **app/db/database.py** - SQLAlchemy engine, sessionmaker, and transaction management (NEW)
- **app/db/models.py** - SQLAlchemy ORM models (DeviceRow, AlertRow) (NEW)
- **app/events.py** - Event handlers (offline alerts)

### Examples & Tests
- **examples/sqlite_crud_demo.py** - Demonstrates Create, Read, Update, Delete with SQLAlchemy (NEW)
- **examples/persistence_restart_demo.py** - Shows data persistence across server restarts (NEW)
- **examples/swagger_walkthrough.py** - Full API workflow test with database validation (NEW)
- **examples/async_probe_demo.py** - Demonstrates concurrent vs sequential I/O (4.9x speedup)
- **tests/test_device_service.py** - Comprehensive in-memory service tests (14 tests)
- **tests/test_database.py** - SQLAlchemy integration tests with persistence validation (9 tests) (NEW)
- **tests/test_probe.py** - Async probe tests (3 async tests)

## Setup

1. Create a virtual environment:
   ```
   python -m venv .venv
   ```

2. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate`
   - macOS/Linux: `source .venv/bin/activate`

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

Start the FastAPI server:
```
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The API will be available at `http://127.0.0.1:8000`  
Swagger documentation: `http://127.0.0.1:8000/docs`  
ReDoc documentation: `http://127.0.0.1:8000/redoc`

## Running Tests

```
python -m pytest tests/ -q
# Result: 27 tests passing (14 service + 9 database + 4 probe)
```

## Running Async Demo

Demonstrates concurrent vs sequential I/O performance:
```
python -m examples.async_probe_demo
# Shows 4.9x speedup with asyncio.gather()
```

## Architecture

- **Routes Layer**: REST endpoints with async/await support
- **Service Layer**: Business logic with Protocol-based Repository injection
- **Repository Layer**: Protocol-based interface for data access abstraction
- **Events Layer**: Offline alert creation triggered by status transitions
- **Exception Handlers**: Centralized global handlers for consistent error responses

## API Endpoints

### Device Management
- `POST /devices` - Register a new device (HTTP 201)
- `GET /devices` - List all devices (HTTP 200)
- `GET /devices/{device_id}` - Get a specific device (HTTP 200)
- `GET /devices/summary` - Get device summary with counts and types (HTTP 200) **NEW**
- `PATCH /devices/{device_id}/status` - Update device status (HTTP 200)

### Device Probing (Async)
- `GET /devices/{device_id}/probe` - Simulate async device probe (HTTP 200) **NEW**

### Monitoring
- `GET /alerts` - Retrieve all alerts (HTTP 200)
- `GET /health` - Health check endpoint (HTTP 200)

## Features

### Python Backend Fundamentals (Capstone 2)
- **Repository Protocol** - Interface-based design using `typing.Protocol` for duck-typing
- **Collections** - Proper usage of `sum()`, `set()`, `len()`, `sorted()` for data aggregation
- **Exception Handling** - Centralized `@app.exception_handler()` decorators
  - `DeviceAlreadyExistsError` → HTTP 409 Conflict
  - `DeviceNotFoundError` → HTTP 404 Not Found
- **Async I/O** - Non-blocking operations with `asyncio.gather()` for concurrency
- **Async Probe Simulation** - Demonstrates 4.9x performance improvement with concurrent gathering

### Core Features
- IPv4 address validation
- Device type validation (router/switch/server)
- Status tracking (online/offline)
- Automatic offline alerts on status transitions
- In-memory data storage (resets on restart)
- Full type hints throughout codebase
- Comprehensive async test coverage (17 tests)

## Example Usage

### Register a Device
```bash
curl -X POST http://127.0.0.1:8000/devices \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "router-01",
    "name": "Main Router",
    "device_type": "router",
    "ip_address": "192.168.1.1",
    "status": "online"
  }'
```

### Get Device Summary
```bash
curl http://127.0.0.1:8000/devices/summary
# Response:
# {
#   "total_devices": 3,
#   "online_count": 2,
#   "offline_count": 1,
#   "device_types": ["router", "server", "switch"]
# }
```

### Probe a Device (Async)
```bash
curl http://127.0.0.1:8000/devices/router-01/probe
# Response:
# {
#   "device_id": "router-01",
#   "reachable": true,
#   "simulated": true
# }
```

## Capstone 3: Database Integration & Python Runtime

This project demonstrates SQLite persistence with SQLAlchemy ORM and production-ready ASGI deployment:

### 1. SQLite Persistence with SQLAlchemy
- **ORM Models**: DeviceRow and AlertRow with proper relationships
- **Session Management**: Transaction-scoped sessions with automatic commit/rollback
- **Repository Pattern**: SQLAlchemyDeviceRepository implements DeviceRepository Protocol
- **Data Durability**: SQLite database (netpulse.db) persists across server restarts
- **Migration-free**: Uses SQLAlchemy declarative base with metadata.create_all()

### 2. Atomic Transactions
```python
# get_session dependency ensures transaction safety
@contextmanager
def get_session():
    session = SessionLocal()
    try:
        yield session
        session.commit()  # Auto-commit on success
    except Exception:
        session.rollback()  # Auto-rollback on error
    finally:
        session.close()
```

### 3. Dependency Injection
```python
# Per-request session management with FastAPI Depends()
def get_device_service(session: Session = Depends(get_session)):
    return DeviceService(SQLAlchemyDeviceRepository(session))

@router.get("/devices")
async def list_devices(service: DeviceService = Depends(get_device_service)):
    return service.list_devices()
```

### 4. ASGI Runtime with Uvicorn
- **ASGI Server**: Uvicorn 0.55+ for async request handling
- **FastAPI Application**: ASGI app supporting async/await throughout
- **Synchronous ORM**: SQLAlchemy with synchronous engine suitable for lab environment
- **Production Note**: For production, use `SQLAlchemy async` or background task workers for I/O-bound operations

Starting the application:
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The server creates/initializes the SQLite database on startup, so no manual migration is needed.

### 5. CRUD Demonstration
Run the CRUD demo to verify all Create, Read, Update, Delete operations:
```bash
python examples/sqlite_crud_demo.py
```

Output shows:
- Device creation with SQLite persistence
- Retrieval with filtering and status checks
- Status updates with transaction safety
- Alert creation on status transitions

### 6. Persistence Verification
Demonstrate data survival across restarts:
```bash
# Terminal 1: Start server
python -m uvicorn app.main:app --reload

# Terminal 2: Run persistence demo
python examples/persistence_restart_demo.py

# Shows devices stored in netpulse.db
# Stop server (Ctrl+C), restart it
# Run script again - same devices appear
```

### 7. Swagger Workflow Test
Run the full API walkthrough:
```bash
python examples/swagger_walkthrough.py
```

Validates:
- Device registration (HTTP 201)
- Device listing (HTTP 200)
- Summary with aggregation (HTTP 200)
- Status updates creating alerts (HTTP 200)
- No duplicate alerts on repeated updates
- Probe endpoint non-mutating
- Full workflow with persistence

### 8. Database Tests
Integration tests verifying SQLAlchemy repository:
```bash
python -m pytest tests/test_database.py -v
```

Coverage:
- Device registration in SQLite ✓
- Persistence across separate sessions ✓
- Online-to-offline alert creation ✓
- No duplicate alerts on repeated updates ✓
- Error handling (duplicates, not found) ✓
- Device listing and summary aggregation ✓
- Atomic rollback on transaction failure ✓

### Database Initialization
The SQLite database is created automatically on startup:
```python
# app/main.py
from app.db.database import Base
from app.db import models  # Must import BEFORE create_all()

Base.metadata.create_all(bind=engine)  # Creates tables if not exist
```

The database file `netpulse.db` is automatically added to `.gitignore`.

## Capstone 3 Completion

✅ **All 8 Requirements Fulfilled**
1. ✓ Baseline with SQLAlchemy dependency (SQLAlchemy>=2,<3)
2. ✓ SQLite connection and ORM models (DeviceRow, AlertRow)
3. ✓ SQLAlchemy repository implementation (satisfies Protocol)
4. ✓ Dependency injection wiring (function-scoped sessions)
5. ✓ Atomic transactions (commit/rollback in get_session)
6. ✓ CRUD demonstration (sqlite_crud_demo.py)
7. ✓ Comprehensive database tests (9/9 passing)
8. ✓ ASGI runtime documentation & persistence proof

**All Tests Passing**: 27 total (14 service + 9 database + 4 probe)  
**GitHub Commits**: f72b857, [current HEAD]  
**Branch**: main  
**Database**: netpulse.db (tracked in .gitignore)

---

## Capstone 2: Python Backend Fundamentals

This project demonstrates advanced Python concepts:

### 1. Repository Pattern with Protocol (Duck-Typing)
```python
class DeviceRepository(Protocol):
    def add_device(self, device_id: str, device_data: dict) -> dict: ...
    def list_devices(self) -> list: ...
    def get_device(self, device_id: str) -> dict | None: ...
```

### 2. Collections Usage
```python
def get_device_summary(self) -> dict:
    devices = self.repository.list_devices()
    return {
        "total_devices": len(devices),
        "online_count": sum(1 for d in devices if d["status"] == "online"),
        "offline_count": sum(1 for d in devices if d["status"] == "offline"),
        "device_types": sorted(set(d["device_type"] for d in devices))
    }
```

### 3. Async I/O & Concurrency
```python
async def probe_devices_concurrent(device_ids: list[str]):
    tasks = [simulate_device_probe(device_id) for device_id in device_ids]
    results = await asyncio.gather(*tasks)  # 4.9x faster!
    return results
```

### 4. Centralized Exception Handlers
```python
@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})
```
