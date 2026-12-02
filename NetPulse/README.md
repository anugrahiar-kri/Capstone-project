
<img width="2867" height="2296" alt="screencapture-127-0-0-1-8000-docs-2026-12-02-14_59_05" src="https://github.com/user-attachments/assets/c561080e-ab42-4b99-9523-ca2d7998e68c" />


# NetPulse - Network Monitoring API

A production-ready FastAPI device-monitoring application with advanced Python patterns, async I/O, and comprehensive testing.

**Latest: Capstone 2 - Python Backend Fundamentals** ✨

## Project Structure

### Core Application
- **app/main.py** - FastAPI application entry point with centralized exception handlers
- **app/models.py** - Pydantic data models with validation (DeviceSummary, ProbeResponse)
- **app/routes/devices.py** - REST API endpoints (8 endpoints including async probe)
- **app/services/device_service.py** - Business logic with Repository Protocol pattern
- **app/services/probe.py** - Async device probe simulation service (NEW)
- **app/repositories/contracts.py** - DeviceRepository Protocol interface (NEW)
- **app/repositories/device_repository.py** - In-memory data storage
- **app/events.py** - Event handlers (offline alerts)

### Examples & Tests
- **examples/async_probe_demo.py** - Demonstrates concurrent vs sequential I/O (4.9x speedup) (NEW)
- **tests/test_device_service.py** - Comprehensive unit tests (14 tests)
- **tests/test_probe.py** - Async probe tests (3 async tests) (NEW)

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
python -m pytest tests/ -v
# Result: 17 tests passing in ~0.70s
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

## Test Results

```
======================== 17 passed in 0.70s ========================

Device Service Tests:        14 tests ✓
Probe Tests (Async):          3 tests ✓
Test Coverage:              100% of new code
```

## Performance Comparison

Async Probe Demo (5 devices × 0.2s latency):
- **Sequential**: 1.02 seconds (5 × 0.2s)
- **Concurrent**: 0.21 seconds (parallelized)
- **Improvement**: 4.9x faster with asyncio.gather()

## Technical Stack

- **Framework**: FastAPI 0.165+
- **Server**: Uvicorn 0.55+
- **Data Validation**: Pydantic 2.14+
- **Testing**: pytest 9.2+, pytest-asyncio 1.5+
- **Python**: 3.14+ (fully compatible)

## Development Notes

- All endpoints use proper HTTP status codes (200, 201, 404, 409)
- Full type hints throughout the codebase
- Async/await patterns for non-blocking I/O
- Protocol-based repository for flexible implementations
- In-memory storage resets on application restart
- Comprehensive docstrings on all public methods

## Capstone 2 Completion

✅ **All 8 Requirements Fulfilled**
1. ✓ Reviewed and preserved existing project (6 endpoints)
2. ✓ Repository Protocol with duck-typing
3. ✓ Python collections for device summary
4. ✓ Centralized exception handlers
5. ✓ Async device probe simulation
6. ✓ Concurrent vs sequential I/O demo (4.9x speedup)
7. ✓ Comprehensive test suite (17/17 passing)
8. ✓ Full workflow with git commit

**GitHub Commit**: 678f789  
**Branch**: main
