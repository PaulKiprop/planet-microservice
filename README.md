# Orbital Tasking Platform

Production-style microservices project that simulates a satellite tasking workflow.

## Overview

The platform:

- accepts task requests with location, priority, and requested time
- evaluates them through a scheduler service
- stores the final decision in PostgreSQL
- exposes the workflow through APIs and a small frontend

## Services

- `scheduler-service`
  - applies scheduling rules
  - returns `accepted`, `queued`, or `rejected`
- `task-service`
  - validates requests
  - calls `scheduler-service`
  - stores and retrieves tasks
- `frontend-service`
  - browser UI for submitting and viewing tasks

## Stack

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- PostgreSQL
- pytest
- Docker Compose
- GitHub Actions

## Implemented

- task creation
- task listing
- task retrieval by ID
- scheduler decisioning
- PostgreSQL persistence
- frontend integration
- Docker support
- CI workflow
- unit and API tests

## Run

Full stack:

```powershell
docker compose up --build
```

Endpoints:

- frontend: `http://localhost:8080`
- task-service: `http://localhost:8000`
- scheduler-service: `http://localhost:8001`

Stop:

```powershell
docker compose down
```

## Local Run

Start `scheduler-service`:

```powershell
cd scheduler-service
..\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Start `task-service`:

```powershell
cd task-service
..\.venv\Scripts\Activate.ps1
$env:DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/orbital_tasking"
$env:SCHEDULER_SERVICE_URL="http://localhost:8001"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Start `frontend-service`:

```powershell
cd frontend-service
..\.venv\Scripts\Activate.ps1
$env:TASK_SERVICE_URL="http://localhost:8000"
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

## Test

```powershell
cd scheduler-service
..\.venv\Scripts\python.exe -m pytest

cd ..\task-service
..\.venv\Scripts\python.exe -m pytest

cd ..\frontend-service
..\.venv\Scripts\python.exe -m pytest
```
