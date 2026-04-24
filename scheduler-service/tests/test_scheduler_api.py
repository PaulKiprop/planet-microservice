from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.api.dependencies import get_scheduler_service
from app.core.config import Settings
from app.domain.scheduler import SchedulerService
from app.main import app


FIXED_NOW = datetime(2026, 4, 18, 9, 0, tzinfo=UTC)


def override_scheduler_service() -> SchedulerService:
    return SchedulerService(settings=Settings(), clock=lambda: FIXED_NOW)


app.dependency_overrides[get_scheduler_service] = override_scheduler_service
client = TestClient(app)


def test_healthcheck_returns_ok() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_schedule_endpoint_accepts_valid_request() -> None:
    response = client.post(
        "/api/v1/schedule",
        json={
            "latitude": 51.5074,
            "longitude": -0.1278,
            "priority": "high",
            "requested_for": "2026-04-18T14:00:00Z",
        },
    )

    body = response.json()

    assert response.status_code == 200
    assert body["decision"] == "accepted"
    assert body["scheduled_window_start"] is not None
    assert body["scheduled_window_end"] is not None


def test_schedule_endpoint_rejects_naive_datetime() -> None:
    response = client.post(
        "/api/v1/schedule",
        json={
            "latitude": 40.7128,
            "longitude": -74.0060,
            "priority": "medium",
            "requested_for": "2026-04-18T14:00:00",
        },
    )

    assert response.status_code == 422
    assert "timezone" in response.text


def test_schedule_endpoint_rejects_invalid_latitude() -> None:
    response = client.post(
        "/api/v1/schedule",
        json={
            "latitude": 91.0,
            "longitude": 20.0,
            "priority": "high",
            "requested_for": "2026-04-18T14:00:00Z",
        },
    )

    assert response.status_code == 422
