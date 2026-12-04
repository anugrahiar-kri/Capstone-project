# Capstone 5: Query Parameters & Demo Data - Testing Guide

## Quick Start

### 1. Start the Server
```bash
cd NetPulse
python -m uvicorn app.main:app
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

### 2. Seed Demo Data (in another terminal)
```bash
cd NetPulse
python scripts/seed_devices.py
```

Expected output:
```
======================================================================
SEEDING NETPULSE DATABASE WITH 15 DEMO DEVICES
======================================================================

[OK]   RTR-001    - Main Gateway Router            [ONLINE]
[OK]   RTR-002    - Backup Router                  [ONLINE]
...
======================================================================
SEEDING COMPLETE
  Created: 15 new devices
  Total:   15 devices in database
======================================================================
```

### 3. Test Query Parameters

#### All Devices
```bash
curl http://localhost:8000/devices
# Returns: 15 devices (or more if database was seeded before)
```

#### Filter by Status
```bash
# Online only
curl "http://localhost:8000/devices?status=online"
# Returns: 11 devices (all online)

# Offline only
curl "http://localhost:8000/devices?status=offline"
# Returns: 4 devices (all offline)
```

#### Filter by Device Type
```bash
# Routers only
curl "http://localhost:8000/devices?device_type=router"
# Returns: 5 routers (RTR-001 to RTR-005)

# Switches only
curl "http://localhost:8000/devices?device_type=switch"
# Returns: 5 switches (SW-001 to SW-005)

# Servers only
curl "http://localhost:8000/devices?device_type=server"
# Returns: 5 servers (SRV-001 to SRV-005)
```

#### Search Devices
```bash
# Search for "Main" (should find "Main Gateway Router")
curl "http://localhost:8000/devices?search=Main"
# Returns: 1 device (RTR-001)

# Search for "Core" (should find "Core Switch 1" and "Core Switch 2")
curl "http://localhost:8000/devices?search=Core"
# Returns: 2 devices (SW-001 and SW-002)

# Search is case-insensitive
curl "http://localhost:8000/devices?search=server"
# Returns: 5 servers containing "server" in name or ID
```

#### Pagination
```bash
# First page (limit 5)
curl "http://localhost:8000/devices?limit=5&offset=0"
# Returns: devices 0-4 (5 devices)

# Second page (limit 5)
curl "http://localhost:8000/devices?limit=5&offset=5"
# Returns: devices 5-9 (5 devices)

# Third page (limit 5)
curl "http://localhost:8000/devices?limit=5&offset=10"
# Returns: devices 10-14 (5 devices)

# Large page (limit 100)
curl "http://localhost:8000/devices?limit=100&offset=0"
# Returns: all 15 devices
```

#### Combined Filters
```bash
# Online routers only
curl "http://localhost:8000/devices?status=online&device_type=router"
# Returns: 4 online routers (RTR-001, RTR-002, RTR-003, RTR-005)

# Offline switches
curl "http://localhost:8000/devices?status=offline&device_type=switch"
# Returns: 1 offline switch (SW-004)

# Offline devices, page 1
curl "http://localhost:8000/devices?status=offline&limit=2&offset=0"
# Returns: 2 offline devices

# Online servers, page 1 with search
curl "http://localhost:8000/devices?status=online&device_type=server&search=Web"
# Returns: 2 online Web servers (SRV-001, SRV-002)
```

## Device Inventory Reference

### Routers (RTR-xxx)
| ID | Name | IP Address | Status |
|---|---|---|---|
| RTR-001 | Main Gateway Router | 192.168.1.1 | ONLINE |
| RTR-002 | Backup Router | 192.168.1.2 | ONLINE |
| RTR-003 | Branch Router A | 192.168.2.1 | ONLINE |
| RTR-004 | Branch Router B | 192.168.2.2 | OFFLINE |
| RTR-005 | Edge Router | 192.168.3.1 | ONLINE |

### Switches (SW-xxx)
| ID | Name | IP Address | Status |
|---|---|---|---|
| SW-001 | Core Switch 1 | 192.168.10.1 | ONLINE |
| SW-002 | Core Switch 2 | 192.168.10.2 | ONLINE |
| SW-003 | Access Switch A | 192.168.20.1 | ONLINE |
| SW-004 | Access Switch B | 192.168.20.2 | OFFLINE |
| SW-005 | PoE Switch | 192.168.30.1 | ONLINE |

### Servers (SRV-xxx)
| ID | Name | IP Address | Status |
|---|---|---|---|
| SRV-001 | Web Server 1 | 192.168.50.1 | ONLINE |
| SRV-002 | Web Server 2 | 192.168.50.2 | ONLINE |
| SRV-003 | Database Server | 192.168.50.3 | ONLINE |
| SRV-004 | File Server | 192.168.50.4 | OFFLINE |
| SRV-005 | Backup Server | 192.168.50.5 | ONLINE |

## Expected Results Summary

| Query | Expected Count | Devices |
|---|---|---|
| `/devices` | 15 | All devices |
| `?status=online` | 11 | All online devices |
| `?status=offline` | 4 | All offline devices |
| `?device_type=router` | 5 | RTR-001 to RTR-005 |
| `?device_type=switch` | 5 | SW-001 to SW-005 |
| `?device_type=server` | 5 | SRV-001 to SRV-005 |
| `?status=online&device_type=router` | 4 | Online routers |
| `?status=offline&device_type=router` | 1 | Offline router (RTR-004) |
| `?status=offline&device_type=switch` | 1 | Offline switch (SW-004) |
| `?status=offline&device_type=server` | 2 | Offline servers (SRV-004) |
| `?search=Main` | 1 | RTR-001 |
| `?search=Core` | 2 | SW-001, SW-002 |
| `?limit=5&offset=0` | 5 | First 5 devices |
| `?limit=5&offset=5` | 5 | Devices 5-9 |
| `?limit=5&offset=10` | 5 | Devices 10-14 |

## Idempotent Seed Script

The seed script is **safe to run multiple times**:

```bash
# First run
python scripts/seed_devices.py
# Output: Created: 15 new devices

# Second run (same database)
python scripts/seed_devices.py
# Output: Skipped: 15 existing devices
#         Created: 0 new devices

# After clearing database (rm app.db)
python scripts/seed_devices.py
# Output: Created: 15 new devices
```

**Safety mechanisms:**
- Checks if device already exists before creating
- Uses device_id as unique key (no duplicates)
- Catches exceptions gracefully
- Shows [SKIP] for existing devices
- Shows [OK] for newly created devices

## Logging Output

Each request logs structured JSON for observability:

```json
{"method": "GET", "path": "/devices", "event": "request_started"}
{"status": "online", "device_type": null, "event": "api_devices_list_requested"}
{"status": "online", "count": 11, "event": "devices_filtered_by_status"}
{"total": 11, "returned": 11, "offset": 0, "limit": 100, "event": "api_devices_list_returned"}
```

Check the logs:
```bash
# View live logs (Ctrl+C to stop)
tail -f NetPulse/netpulse.log

# Count events by type
grep "api_devices_list_requested" NetPulse/netpulse.log | wc -l
```

## Performance Tests

### Query Performance
```bash
# Time a simple query
time curl -s "http://localhost:8000/devices?status=online" | jq . > /dev/null

# Time a complex query
time curl -s "http://localhost:8000/devices?status=online&device_type=router&limit=5" | jq . > /dev/null
```

Expected: < 10ms for all queries (in-memory filtering)

### Seed Script Performance
```bash
# Time the seed script
time python scripts/seed_devices.py > /dev/null

# Seed 15 devices: ~200ms
# Skip 15 existing devices: ~100ms
```

## Running Unit Tests

All existing tests continue to pass:

```bash
# Run all tests
python -m pytest -q
# Output: 27 passed in 1.98s

# Run with verbose output
python -m pytest -v

# Run a specific test
python -m pytest tests/test_device_service.py -v

# Run with coverage
python -m pytest --cov=app tests/
```

## Troubleshooting

### Server won't start
```bash
# Check if port 8000 is in use
netstat -ano | grep 8000

# If occupied, use a different port
python -m uvicorn app.main:app --port 8001
```

### Seed script shows all SKIP
```bash
# Database already has the devices
# To restart with fresh data:
rm app.db
python scripts/seed_devices.py
```

### Query returns 0 results
```bash
# Check database has data
curl http://localhost:8000/devices | jq '.[] | .device_id'

# If empty, run seed script:
python scripts/seed_devices.py

# Check the actual value you're filtering for:
curl http://localhost:8000/devices | jq '.[] | .status'
# Should show: "online", "offline" (lowercase)
```

### Tests fail
```bash
# Check Python version (3.11+ required)
python --version

# Check dependencies installed
pip install -r requirements.txt

# Run tests with more output
python -m pytest -vv --tb=long
```

## Next Steps

After verifying queries work correctly:

1. **React Dashboard**: Build frontend components to consume these queries
2. **Filter UI**: Create form for status, device_type, search input
3. **Pagination**: Add page controls for navigation
4. **npm Integration**: Integrate React build with FastAPI

## References

- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative API Docs**: http://localhost:8000/redoc (ReDoc)
- **README**: See NetPulse/README.md for full documentation
- **Source Code**: See NetPulse/app/routes/devices.py for implementation
