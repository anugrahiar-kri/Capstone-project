


# NetPulse - Network Monitoring API

A layered FastAPI device-monitoring application with in-memory storage and offline-transition alerts.

## Project Structure<img width="2867" height="1899" alt="screencapture-127-0-0-1-8000-docs-2026-12-01-15_18_31" src="https://github.com/user-attachments/assets/3dfb5686-a1ab-4896-961a-c93ae6a9a0bd" />


- **app/main.py** - FastAPI application entry point
- **app/models.py** - Pydantic data models for validation
- **app/routes/devices.py** - REST API endpoints
- **app/services/device_service.py** - Business logic and service layer
- **app/repositories/device_repository.py** - In-memory data storage
- **app/events.py** - Event handlers (offline alerts)
- **tests/test_device_service.py** - Unit tests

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
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`
Swagger documentation: `http://127.0.0.1:8000/docs`

## Running Tests

```
python -m pytest -v
```

## Architecture

- **Routes Layer**: REST endpoints that translate HTTP requests to service calls
- **Service Layer**: Business logic, validation, and event triggering
- **Repository Layer**: Data access abstraction with in-memory storage
- **Events Layer**: Offline alert creation triggered by status transitions

## API Endpoints

- `POST /devices` - Register a new device (HTTP 201)
- `GET /devices` - List all devices
- `GET /devices/{device_id}` - Get a specific device
- `PATCH /devices/{device_id}/status` - Update device status
- `GET /alerts` - Retrieve all alerts
- `GET /health` - Health check endpoint

## Features

- IPv4 address validation
- Device type validation (router/switch/server)
- Status tracking (online/offline)
- Automatic offline alerts on status transitions
- In-memory data storage (resets on restart)
- Full test coverage
