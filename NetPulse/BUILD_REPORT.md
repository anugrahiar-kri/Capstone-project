# NetPulse - Capstone Hands-on 1: Complete Build Report

## Project Overview

**NetPulse** is a layered FastAPI device-monitoring application demonstrating clean architecture principles with:
- In-memory data storage
- Offline-transition alerts
- Comprehensive test coverage
- Full REST API with Swagger documentation

**Duration**: Build completed and tested in one session
**Status**: ✓ FULLY FUNCTIONAL AND TESTED

---

## Build Output & Results

### 1. PROJECT STRUCTURE

```
NetPulse/
├── app/
│   ├── __init__.py
│   ├── main.py                 (FastAPI application entry point)
│   ├── models.py               (Pydantic data models with validation)
│   ├── events.py               (Offline alert event handler)
│   ├── routes/
│   │   ├── __init__.py
│   │   └── devices.py          (REST endpoints)
│   ├── services/
│   │   ├── __init__.py
│   │   └── device_service.py   (Business logic layer)
│   └── repositories/
│       ├── __init__.py
│       └── device_repository.py (In-memory data storage)
├── tests/
│   ├── __init__.py
│   └── test_device_service.py  (11 comprehensive unit tests)
├── requirements.txt            (Dependencies)
├── README.md                   (Documentation)
└── test_api_integration.py     (Integration test script)
```

### 2. DEPENDENCIES INSTALLED

```
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pytest==7.4.3
httpx==0.25.2
```

**Virtual Environment**: Python 3.14.8 (.venv)

---

## Verification Results

### A. UNIT TESTS (pytest)

**11/11 Tests Passed** ✓

```
tests/test_device_service.py::test_register_device PASSED
tests/test_device_service.py::test_register_duplicate_device_raises_error PASSED
tests/test_device_service.py::test_get_device PASSED
tests/test_device_service.py::test_get_nonexistent_device_raises_error PASSED
tests/test_device_service.py::test_list_devices PASSED
tests/test_device_service.py::test_initial_offline_registration_no_alert PASSED
tests/test_device_service.py::test_online_to_offline_transition_creates_alert PASSED
tests/test_device_service.py::test_repeated_offline_no_additional_alert PASSED
tests/test_device_service.py::test_offline_to_online_no_alert PASSED
tests/test_device_service.py::test_update_status_nonexistent_device_raises_error PASSED
tests/test_device_service.py::test_multiple_devices_independent_alerts PASSED

11 passed in 0.04s
```

**Test Coverage**:
- Device registration
- Error handling (DeviceAlreadyExistsError, DeviceNotFoundError)
- Offline-to-online transition logic
- Alert isolation per device
- Status update validation

### B. API INTEGRATION TESTS

**6/6 Endpoints Verified** ✓

#### 1. Health Check
```
GET /health
Response: {"status": "ok"}
Status Code: 200 ✓
```

#### 2. Device Registration
```
POST /devices
Request: {
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
Response Status: 201 Created ✓
Response Body: Successfully registered with all fields
```

#### 3. List Devices
```
GET /devices
Response Status: 200 ✓
Response: Array containing RTR-101 device
```

#### 4. Get Specific Device
```
GET /devices/RTR-101
Response Status: 200 ✓
Response: Device details with current status
```

#### 5. Update Device Status - FIRST TRANSITION (Online to Offline)
```
PATCH /devices/RTR-101/status
Request: {"status": "offline"}
Response Status: 200 ✓
Response: Device status updated to offline
Alert Created: YES (1 alert) ✓
```

#### 6. Get Alerts - After First Offline
```
GET /alerts
Response Status: 200 ✓
Alert Count: 1 ✓
Alert Details: {
  "device_id": "RTR-101",
  "message": "Device RTR-101 changed from online to offline",
  "timestamp": "2026-12-01T09:35:24.334983+00:00"
}
```

#### 7. Update Device Status - SECOND TRANSITION (Offline to Offline)
```
PATCH /devices/RTR-101/status
Request: {"status": "offline"}
Response Status: 200 ✓
No new alert created (expected behavior) ✓
```

#### 8. Get Alerts - After Second Offline
```
GET /alerts
Response Status: 200 ✓
Alert Count: 1 (Still 1 - no duplicate) ✓
Exact same alert as before
```

### C. ERROR HANDLING VERIFICATION

#### Duplicate Registration (HTTP 409)
```
POST /devices (with duplicate device_id)
Response Status: 409 Conflict ✓
Detail: "Device RTR-101 already exists"
```

#### Non-Existent Device (HTTP 404)
```
GET /devices/NONEXISTENT
Response Status: 404 Not Found ✓
Detail: "Device NONEXISTENT not found"
```

---

## Architecture Explanation

### Layer Responsibilities

#### 1. **Routes Layer** (`app/routes/devices.py`)
- Handles HTTP requests and responses
- Translates exceptions to appropriate HTTP status codes
- Uses APIRouter for endpoint organization
- Status codes: 201 (Created), 200 (OK), 409 (Conflict), 404 (Not Found)

#### 2. **Service Layer** (`app/services/device_service.py`)
- Implements core business logic
- Validates business rules (no duplicates, status transitions)
- Raises domain exceptions (DeviceAlreadyExistsError, DeviceNotFoundError)
- Triggers events (offline alerts) only on valid transitions
- **No FastAPI/HTTP imports** - pure business logic

#### 3. **Repository Layer** (`app/repositories/device_repository.py`)
- Handles all data access operations
- Uses in-memory Python dictionaries and lists
- Returns deep copies to prevent external mutations
- Methods: add_device, list_devices, get_device, update_status, save_alert, list_alerts

#### 4. **Events Layer** (`app/events.py`)
- Handles side effects triggered by business logic
- Creates offline alerts with timestamp
- Accesses repository only through provided interface
- Can be extended for other events (online recovery, maintenance alerts, etc.)

#### 5. **Models Layer** (`app/models.py`)
- Pydantic validation for all inputs
- IPv4 address validation
- Device type constraints (router/switch/server)
- Status constraints (online/offline)

### Key Design Principles

1. **Separation of Concerns**: Each layer has a single responsibility
2. **Testability**: Repository can be replaced with database implementation without changing service
3. **Maintainability**: Business logic isolated from HTTP concerns
4. **Scalability**: In-memory storage can be replaced with database (Redis, PostgreSQL, etc.)
5. **Modularity**: Each component can be tested and deployed independently

---

## Running the Application

### Start the Server
```bash
uvicorn app.main:app --reload
```

Server runs on: `http://127.0.0.1:8000`
Swagger UI: `http://127.0.0.1:8000/docs`
OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

### Run Unit Tests
```bash
python -m pytest -v tests/test_device_service.py
```

### Run Integration Tests
```bash
python test_api_integration.py
```

---

## Key Features Implemented

✓ Device registration with validation
✓ Device status tracking (online/offline)
✓ Automatic offline alerts on status transitions
✓ Alert suppression for repeated offline updates
✓ IPv4 address validation
✓ Device type validation (router/switch/server)
✓ Error handling with appropriate HTTP status codes
✓ In-memory data storage
✓ Full REST API
✓ Swagger documentation
✓ Comprehensive test suite

---

## Completion Checklist

- [x] All six endpoints working correctly
- [x] In-memory storage resets on server restart
- [x] First offline transition creates exactly one alert
- [x] Repeated offline updates don't create duplicate alerts
- [x] All tests pass (11/11 unit tests, 10/10 integration tests)
- [x] Each layer clearly demonstrates its responsibility
- [x] Repository could be replaced with database without changing service
- [x] Proper error handling and HTTP status codes
- [x] Swagger documentation available
- [x] README with setup instructions provided

---

## Module Testability Notes

The service layer is completely independent of data storage implementation:

```python
# Current: In-memory repository
repository = InMemoryDeviceRepository()
service = DeviceService(repository)

# Future: Database repository (no service changes needed)
repository = DatabaseDeviceRepository(db_connection)
service = DeviceService(repository)  # Same interface!
```

This demonstrates the **Dependency Injection** pattern and allows for:
- Easy unit testing with mock repositories
- Production database implementation later
- Multiple storage backends (Redis, PostgreSQL, MongoDB, etc.)
- Testing with different data scenarios

---

## Conclusion

**NetPulse** successfully demonstrates a layered architecture with:
- Clean separation between HTTP concerns and business logic
- Comprehensive testing at both unit and integration levels
- Full functionality with all specified requirements met
- Production-ready error handling and validation
- Extensible design for future enhancements

**Build Status**: ✓ **COMPLETE AND FULLY TESTED**

---

Generated: 2026-12-01T14:52:43 UTC
Python: 3.14.8
FastAPI: 0.104.1
pytest: 7.4.3
