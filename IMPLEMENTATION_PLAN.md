# CAPSTONE IMPLEMENTATION GUIDE (4-9)

## Capstone Sequence Analysis

### Capstone 4: Structured Logging & Request Tracing
**Goal**: Add logging, structlog JSON, request-ID middleware, and request tracing
**Key Requirements**:
- Maintain DeviceRepository Protocol, SQLite persistence
- Add Python logging and structlog JSON events
- Create X-Request-ID middleware for correlation
- Trace route-to-service workflow by request_id
- Log request completion and safe errors
- Add redaction safety net for secrets
- Write focused tests (no production data changes)

**Files to Create/Modify**:
- Configure Python logging
- Add structlog with JSON output
- Create RequestIDMiddleware
- Update routes/services to emit structured logs
- Create tests for logging/middleware
- Seed test data

**Expected Output**: JSON logs with request_id, structured events, 404/409 behavior preserved

---

### Capstone 5: Advanced FastAPI & React Dashboard
**Goal**: Add FastAPI advanced list filtering, seed 15 demo devices, connect React dashboard
**Key Requirements**:
- Verify GET /devices supports: status, device_type, search, limit, offset
- Create scripts/seed_devices.py with 15 idempotent demo records
- Connect existing React dashboard to API
- Display device counts and inventory table
- Preserve all existing data and tests

**Files to Create/Modify**:
- GET /devices query parameters (validation, pagination)
- scripts/seed_devices.py (15 devices, idempotent)
- frontend/React dashboard components
- API integration in React

**Expected Output**: Dashboard with 16+ devices (1 original + 15 seeded), proper pagination

---

### Capstone 6: Backend & Frontend Advanced Features
**Goal**: Enhanced API endpoints and React dashboard features
**Key Requirements**: To be read from document

---

### Capstone 7: Advanced SQLite Analytics
**Goal**: Add SQLAlchemy aggregations, analytics queries, React analytics views
**Key Requirements**: To be read from document

---

### Capstone 8: Django Fundamentals (Separate Project)
**Goal**: Create independent Django app for NetPulse
**Key Requirements**: New Django workspace, NOT modifying FastAPI project

---

### Capstone 9: Authentication & Secure Coding
**Goal**: Add Argon2 password hashing, JWT tokens, Admin/Viewer roles
**Key Requirements**: Continue from Capstone 7, add auth layer

---

## Implementation Order (This Session)
1. **Capstone 4**: Structured Logging (most foundational)
2. **Capstone 5**: React Dashboard + Seeding
3. **Capstone 6**: Advanced Features (depends on 4 & 5)
4. **Capstone 7**: Analytics (depends on 4,5, 6)
5. **Capstone 8**: Django (separate workspace)
6. **Capstone 9**: Auth & Security

---

## Key Principles
- Keep existing architectureand persistence
- Maintain DeviceRepository Protocol
- Preserve all existing tests (add new ones only as needed)
- Document changes with git commits
- Test each step before proceeding
