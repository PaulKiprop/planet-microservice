# Orbital Tasking Platform

Orbital Tasking Platform is a production-style backend microservices project built with Python and FastAPI. It simulates a satellite tasking workflow where a client submits a task request, the platform evaluates scheduling constraints, and the final scheduling decision is stored and returned.

## Architecture

The system currently contains two microservices:

- `scheduler-service`
  - Receives task requests
  - Applies scheduling rules
  - Returns `accepted`, `queued`, or `rejected`
- `task-service`
  - Accepts client task requests
  - Validates payloads
  - Stores task records in PostgreSQL
  - Calls `scheduler-service`
  - Saves the returned decision and scheduling window
- `frontend-service`
  - Provides a browser UI for operators
  - Submits new task requests
  - Loads recent tasks and their scheduling outcomes
  - Consumes `task-service` through proxy endpoints

## Tech Stack

- Python 3.11+
- FastAPI
- Pydantic
- SQLAlchemy
- PostgreSQL
- pytest
- Docker and Docker Compose
- GitHub Actions
- HTML, CSS, and vanilla JavaScript

## Repository Structure

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── frontend-service/
│   ├── app/
│   ├── tests/
│   ├── .dockerignore
│   ├── Dockerfile
│   └── pyproject.toml
├── scheduler-service/
│   ├── app/
│   ├── tests/
│   ├── .dockerignore
│   ├── Dockerfile
│   └── pyproject.toml
├── task-service/
│   ├── app/
│   ├── tests/
│   ├── .dockerignore
│   ├── Dockerfile
│   └── pyproject.toml
├── docker-compose.yml
└── README.md
```

## Current API Surface

### scheduler-service

- `GET /api/v1/health`
- `POST /api/v1/schedule`

### task-service

- `GET /api/v1/health`
- `POST /api/v1/tasks`
- `GET /api/v1/tasks`
- `GET /api/v1/tasks/{task_id}`

### frontend-service

- `GET /`
- `GET /health`
- `GET /api/tasks`
- `POST /api/tasks`

## Prerequisites

For local development:

- Windows PowerShell
- A working Python interpreter
- The repo-local virtual environment at `.venv`
- Docker Desktop if you want PostgreSQL or the full stack via containers

This repository already uses a local virtual environment at:

```powershell
D:\dev\python\planet-microservice\.venv
```

## Local Development Walkthrough

This mode is best when you want fast reloads while developing.

### 1. Activate the virtual environment

From the repository root:

```powershell
cd D:\dev\python\planet-microservice
.\.venv\Scripts\Activate.ps1
```

### 2. Start PostgreSQL

If you do not already have a local PostgreSQL instance, the simplest option is to run it in Docker:

```powershell
docker run --name orbital-postgres `
  -e POSTGRES_DB=orbital_tasking `
  -e POSTGRES_USER=postgres `
  -e POSTGRES_PASSWORD=postgres `
  -p 5432:5432 `
  -d postgres:16-alpine
```

If you already have PostgreSQL running locally, use these settings:

- database: `orbital_tasking`
- user: `postgres`
- password: `postgres`
- port: `5432`

### 3. Start scheduler-service

Open a new PowerShell terminal:

```powershell
cd D:\dev\python\planet-microservice
.\.venv\Scripts\Activate.ps1
cd .\scheduler-service
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Service URL:

- `http://localhost:8001`

Health check:

- `http://localhost:8001/api/v1/health`

### 4. Start task-service

Open another PowerShell terminal:

```powershell
cd D:\dev\python\planet-microservice
.\.venv\Scripts\Activate.ps1
cd .\task-service
$env:DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/orbital_tasking"
$env:SCHEDULER_SERVICE_URL="http://localhost:8001"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Service URL:

- `http://localhost:8000`

Health check:

- `http://localhost:8000/api/v1/health`

### 5. Start frontend-service

Open a third PowerShell terminal:

```powershell
cd D:\dev\python\planet-microservice
.\.venv\Scripts\Activate.ps1
cd .\frontend-service
$env:TASK_SERVICE_URL="http://localhost:8000"
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

Frontend URL:

- `http://localhost:8080`

Health check:

- `http://localhost:8080/health`

### 6. Submit a task request

Use PowerShell to create a task through `task-service`:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri "http://localhost:8000/api/v1/tasks" `
  -ContentType "application/json" `
  -Body '{"latitude":52.52,"longitude":13.405,"priority":"high","requested_for":"2026-04-19T12:00:00Z"}'
```

Expected response shape:

```json
{
  "id": "uuid",
  "latitude": 52.52,
  "longitude": 13.405,
  "priority": "high",
  "requested_for": "2026-04-19T12:00:00+00:00",
  "decision": "accepted",
  "decision_reason": "Request fits current scheduling constraints.",
  "scheduled_window_start": "2026-04-19T11:45:00+00:00",
  "scheduled_window_end": "2026-04-19T12:15:00+00:00",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

### 7. Fetch the saved task

Replace `<TASK_ID>` with the ID returned by the create request:

```powershell
Invoke-RestMethod `
  -Method Get `
  -Uri "http://localhost:8000/api/v1/tasks/<TASK_ID>"
```

### 8. Call scheduler-service directly

If you want to test only the scheduling logic:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri "http://localhost:8001/api/v1/schedule" `
  -ContentType "application/json" `
  -Body '{"latitude":52.52,"longitude":13.405,"priority":"high","requested_for":"2026-04-19T12:00:00Z"}'
```

## Docker Walkthrough

This mode is best when you want the full stack running together.

### 1. Start the stack

From the repository root:

```powershell
cd D:\dev\python\planet-microservice
docker compose up --build
```

This starts:

- `postgres` on `localhost:5432`
- `scheduler-service` on `localhost:8001`
- `task-service` on `localhost:8000`
- `frontend-service` on `localhost:8080`

### 2. Verify health endpoints

```powershell
Invoke-RestMethod -Method Get -Uri "http://localhost:8001/api/v1/health"
Invoke-RestMethod -Method Get -Uri "http://localhost:8000/api/v1/health"
```

### 3. Submit and fetch tasks

The same API requests shown in the local workflow work unchanged in Docker mode, because the services are exposed on the same localhost ports.

### 4. Open the frontend

Open this URL in a browser:

- `http://localhost:8080`

### 5. Stop the stack

```powershell
docker compose down
```

To also remove the PostgreSQL volume:

```powershell
docker compose down -v
```

## Running Tests

Run each service test suite from its own directory.

### scheduler-service tests

```powershell
cd D:\dev\python\planet-microservice\scheduler-service
..\.venv\Scripts\python.exe -m pytest
```

### task-service tests

```powershell
cd D:\dev\python\planet-microservice\task-service
..\.venv\Scripts\python.exe -m pytest
```

### frontend-service tests

```powershell
cd D:\dev\python\planet-microservice\frontend-service
..\.venv\Scripts\python.exe -m pytest
```

## What The Tests Cover

### scheduler-service

- valid scheduling decisions
- queued decisions for lower-priority short-notice requests
- rejected decisions for invalid lead time
- rejected decisions for unsupported latitude
- API validation errors

### task-service

- task creation flow
- task listing flow
- scheduler integration through a mocked client
- task retrieval by ID
- invalid request payloads
- 404 behavior for missing tasks
- 503 behavior when scheduler is unavailable

### frontend-service

- index page delivery
- proxy retrieval of tasks
- proxy submission of task requests
- health endpoint behavior

## Scheduling Rules Implemented

The scheduler currently applies these rules:

- reject if absolute latitude is greater than `85.0`
- reject if lead time is less than `2 hours`
- queue low-priority requests if lead time is less than `24 hours`
- queue medium-priority requests if lead time is less than `6 hours`
- accept otherwise

Accepted requests receive a scheduling window centered around the requested time. The current window size is `30 minutes`.

## Example Scenarios

### Accepted

```json
{
  "latitude": 52.52,
  "longitude": 13.405,
  "priority": "high",
  "requested_for": "2026-04-19T12:00:00Z"
}
```

### Queued

```json
{
  "latitude": 48.8566,
  "longitude": 2.3522,
  "priority": "low",
  "requested_for": "2026-04-18T18:00:00Z"
}
```

### Rejected

```json
{
  "latitude": 10.0,
  "longitude": 10.0,
  "priority": "high",
  "requested_for": "2026-04-18T09:30:00Z"
}
```

## CI

GitHub Actions workflow:

- [`.github/workflows/ci.yml`](.github/workflows/ci.yml)

The workflow:

- checks out the repository
- installs Python 3.13
- installs each service with dev dependencies
- runs `pytest` for each service independently

## Useful Files

- [`docker-compose.yml`](docker-compose.yml)
- [`frontend-service/Dockerfile`](frontend-service/Dockerfile)
- [`scheduler-service/Dockerfile`](scheduler-service/Dockerfile)
- [`task-service/Dockerfile`](task-service/Dockerfile)
- [`frontend-service/app/main.py`](frontend-service/app/main.py)
- [`scheduler-service/app/main.py`](scheduler-service/app/main.py)
- [`task-service/app/main.py`](task-service/app/main.py)
- [`.github/workflows/ci.yml`](.github/workflows/ci.yml)

## Common Commands

Start local scheduler:

```powershell
cd D:\dev\python\planet-microservice\scheduler-service
..\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Start local task service:

```powershell
cd D:\dev\python\planet-microservice\task-service
..\.venv\Scripts\Activate.ps1
$env:DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/orbital_tasking"
$env:SCHEDULER_SERVICE_URL="http://localhost:8001"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Run Docker stack:

```powershell
docker compose up --build
```

Open the frontend:

```powershell
start http://localhost:8080
```

Run all current tests manually:

```powershell
cd D:\dev\python\planet-microservice\scheduler-service
..\.venv\Scripts\python.exe -m pytest
cd ..\task-service
..\.venv\Scripts\python.exe -m pytest
cd ..\frontend-service
..\.venv\Scripts\python.exe -m pytest
```
