# NetPulse capstone: Hands-on 1-9
<img width="2880" height="2642" alt="screencapture-127-0-0-1-8002-docs-2026-12-03-14_27_48" src="https://github.com/user-attachments/assets/9a85d9e2-75bd-4a69-97c8-14613ef268f4" />
<img width="2880" height="4618" alt="screencapture-localhost-8080-frontend-dashboard-html-2026-12-04-14_14_24" src="https://github.com/user-attachments/assets/5c9e785c-b9b0-4791-b214-69b4d5b3c994" />
<img width="2880" height="1530" alt="screencapture-localhost-8080-frontend-dashboard-html-2026-12-04-14_14_40" src="https://github.com/user-attachments/assets/a8240465-8061-46f9-97da-f68fc2e004d8" />
<img width="2880" height="1674" alt="screencapture-localhost-8080-frontend-dashboard-html-2026-12-04-14_14_51" src="https://github.com/user-attachments/assets/ee768a7b-d332-4db9-992b-3447715f2deb" />
<img width="2880" height="2380" alt="screencapture-localhost-8080-frontend-dashboard-html-2026-12-04-14_17_21" src="https://github.com/user-attachments/assets/2ff7ba2b-4ff1-4269-8c9d-13b02d91f8f0" />


NetPulse is a local learning project for managing network devices and alerts.
Hands-on 1-7 use the FastAPI application and its React frontend. Hands-on 8
is a **separate Django application** inside this folder, with its own database.
The FastAPI application includes a local-only, single-user login. It does not
implement all Hands-on 9 security requirements and is not production-ready.

## Project layout

```text
Capstone1/
  app/                      FastAPI routes, services, repositories and SQLite models
  tests/                    FastAPI tests
  examples/                 Async probe and SQLite demonstrations
  scripts/                  Optional FastAPI demo-data scripts
  netpulse.db               FastAPI SQLite database
  frontend/                 React, TypeScript and Vite dashboard
  frontend-react/           Separate React/Vite starter, not the NetPulse dashboard
  dashboard.html            Standalone HTML dashboard
  django_netpulse_admin/    Independent Hands-on 8 Django project and db.sqlite3
  docs-extracted/           Extracted Hands-on 5-9 exercise instructions
```

The Django project was moved into `Capstone1/django_netpulse_admin`; do not
mix its `db.sqlite3` with FastAPI's `netpulse.db`. Older historical documents
may still contain the former Django folder path or outdated completion claims;
use the commands in this README instead.

## Hands-on 1-9 overview

1. **FastAPI foundations:** define device models and HTTP routes, validate
   requests and explore the API with Swagger.
2. **Application architecture:** separate routes, business services,
   repositories and alert events. An alert is created when a device changes
   from online to offline; repeating the same status does not create another.
3. **Python, async and persistence:** use SQLite with SQLAlchemy and compare
   sequential and concurrent simulated probes. Probes do not ping real devices
   or update device status.
4. **Structured logging:** JSON logs and the `X-Request-ID` response header
   help trace requests through the application.
5. **API and React:** list, search and filter devices; optionally seed demo
   devices; connect the Vite dashboard to FastAPI.
6. **Device management:** register devices and use search, status and type
   filters in the React dashboard.
7. **Analytics and alerts:** query `/analytics/devices` for device counts,
   alert counts, repeated-alert devices and recent alerts. An analytics React
   component exists, but it is not currently mounted in the main dashboard.
8. **Django fundamentals:** the independent Django application uses its own
   ORM, SQLite database, admin, views and templates. See the Django section
   below for its actual setup and limitations.
9. **Authentication and secure coding:** the exercise calls for password
   hashing, JWT login, admin/viewer roles and protected frontend/backend routes.
   The local login uses a configured username and password and an in-memory
   session; JWT, roles, password hashing and the remaining production controls
   are not implemented. Do not expose this development app to untrusted networks.

The extracted instructions for Hands-on 5-9 are in `docs-extracted/`.
They describe the exercise goals and reference outcomes, not necessarily the
current implementation or local database counts.

## FastAPI setup and run

From `Capstone1` in PowerShell, with Python installed:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "from pathlib import Path; import secrets; p = Path('.env'); f = p.open('x', encoding='utf-8'); f.write('NETPULSE_USERNAME=admin\nNETPULSE_PASSWORD=' + secrets.token_urlsafe(18) + '\n'); f.close()"
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

Use the existing `.venv` if it is already configured. In VS Code select
`.venv\Scripts\python.exe` as the Python interpreter. Run the `.env` creation
command only when no `.env` exists; it deliberately refuses to overwrite one.
Open the ignored `.env` locally to find or change the login credentials;
restart the API after changing them. Do not share or commit the file. Open
http://127.0.0.1:8001/docs for Swagger or
http://127.0.0.1:8001/health for the health check. The root redirects to
Swagger. Stop the server with Ctrl+C. Port 8001 matches the React proxy; if
you change it, also update `frontend/vite.config.ts`.

Run FastAPI commands from `Capstone1`: its SQLite URL is relative to the
current working directory. `pytest tests -q` selects the backend suite;
running pytest over the entire root currently causes a duplicate `test_api.py`
collection error.

### API walkthrough

In Swagger, use `POST /auth/login` with the local `.env` credentials first.
The browser stores an HTTP-only session cookie for subsequent requests:

1. Register a device with `POST /devices`, for example:

   ```json
   {
     "device_id": "RTR-101",
     "name": "Branch Router",
     "device_type": "router",
     "ip_address": "192.168.10.1",
     "status": "online"
   }
   ```

   A duplicate ID returns HTTP 409. Use a fresh ID if it already exists.
2. Use `GET /devices`, `GET /devices/summary`, or combine filters such as
   `GET /devices?status=online&device_type=router&search=Branch`. The list
   endpoint also accepts `limit` and `offset`.
3. Use `PATCH /devices/{device_id}/status` with `{"status": "offline"}`.
   Check `GET /alerts`; repeating the same update does not add another
   transition alert. Records persist across restarts.
4. Use `GET /devices/{device_id}/probe` for a simulated check and
   `GET /analytics/devices` for device and alert analytics.

The static `/devices/summary` route is reserved; do not use `summary` as a
device ID. Include `X-Request-ID: lab-trace-201` in a request to correlate
its response and structured logs. Invalid request IDs are replaced.

### Optional demo data and examples

Back up `netpulse.db` before changing data. These scripts add demo records to
the current database; they do not reset it. Device seeding skips existing
demo IDs. Alert seeding skips matching device-ID/message pairs; review the
script and ensure its referenced demo devices exist before running it.

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_devices
.\.venv\Scripts\python.exe -m scripts.seed_alerts
.\.venv\Scripts\python.exe -m examples.async_probe_demo
.\.venv\Scripts\python.exe -m examples.sqlite_crud_demo
```

## React dashboard

Install Node.js and npm. With FastAPI running on port 8001, open a second
PowerShell terminal:

```powershell
cd frontend
npm install
npm run build
npm run dev
```

Open the URL Vite prints, normally http://localhost:5173/. The Vite proxy
forwards `/api` requests to FastAPI. The dashboard includes device summary,
registration, inventory, search and filters. The analytics component is not
mounted by `Dashboard.tsx`; use the analytics API or inspect the standalone
`dashboard.html` separately. The `frontend-react/` folder is a separate
starter and is not used by these commands.

For the standalone `frontend/dashboard.html`, run the API on port 8000,
then serve the frontend:

```powershell
python -m http.server 8080 --bind 127.0.0.1 --directory frontend
```

Open http://127.0.0.1:8080/dashboard.html and sign in with the credentials
in the local `.env`. Use Log out in the sidebar to end the session.
The API and dashboard must use the same hostname (`127.0.0.1` or `localhost`).
Sessions expire after eight hours and are lost on API restart. This is a
single-process local development login over HTTP, without rate limiting,
password hashing or production-grade security. Do not expose either server
to untrusted networks.

## Hands-on 8: independent Django project

The Django project remains separate from FastAPI even though its folder is
now inside `Capstone1`. Its `manage.py`, templates, admin, migrations and
`db.sqlite3` belong only to Django. From a new PowerShell terminal:

```powershell
cd django_netpulse_admin
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "from pathlib import Path; import secrets; p = Path('.env'); p.write_text('DJANGO_SECRET_KEY=' + secrets.token_hex(32) + '\n', encoding='utf-8') if not p.exists() else print('.env already exists; not overwritten')"
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8085
```

Create a superuser interactively only if needed; do not share its password.
The generated `.env` is local and ignored by Git. Keep it private and do not
replace its key after creating Django sessions unless you intend to invalidate them.
Open http://127.0.0.1:8085/ for the overview,
http://127.0.0.1:8085/devices/ for inventory filters, and
http://127.0.0.1:8085/admin/ for Django Admin CRUD. The dashboard counts
come from the Django database. Stop the server with Ctrl+C.

The request flow is browser -> URL -> view -> Django ORM -> SQLite ->
template -> browser. The optional `seed_data.py` adds five sample devices;
it does not create an admin account. Use interactive superuser creation.
This project does not currently have the exercise's 15-device management
command or its specified test suite. Its development settings are not safe
for production.

## Validation and troubleshooting

- Backend: run `.\.venv\Scripts\python.exe -m pytest tests -q` from
  `Capstone1`. Tests use isolated data; counts depend on the current code.
- Frontend: run `npm run build` from `frontend`; verify browser interactions
  separately with the API running.
- Django: run `manage.py check` from `django_netpulse_admin` using its
  interpreter. Keep the two projects' ports and databases separate.
- If a port is busy, stop the application using it or select another port.
  Update the Vite proxy if changing the FastAPI port.
- Preserve and back up both SQLite files before migrations or demo-data
  changes. Never publish database files, passwords, tokens or secrets.
