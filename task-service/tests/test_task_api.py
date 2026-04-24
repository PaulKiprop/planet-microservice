from collections.abc import Generator
from datetime import UTC, datetime
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_scheduler_client
from app.db.base import Base
from app.db.session import get_session
from app.models.task import Task  # noqa: F401
from app.schemas.task import ScheduleDecisionPayload
from app.main import create_app


class FakeSchedulerClient:
    def evaluate(self, payload):
        if payload.priority == "low":
            return ScheduleDecisionPayload(
                decision="queued",
                reason="Queued for capacity balancing.",
                scheduled_window_start=None,
                scheduled_window_end=None,
            )
        return ScheduleDecisionPayload(
            decision="accepted",
            reason="Accepted for execution.",
            scheduled_window_start=datetime(2026, 4, 18, 14, 0, tzinfo=UTC),
            scheduled_window_end=datetime(2026, 4, 18, 14, 30, tzinfo=UTC),
        )

    def close(self) -> None:
        return None


TEST_ENGINE = create_engine(
    "sqlite+pysqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    future=True,
)
TestingSessionLocal = sessionmaker(
    bind=TEST_ENGINE,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session,
)
Base.metadata.create_all(bind=TEST_ENGINE)


def override_get_session() -> Generator[Session, None, None]:
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


def override_get_scheduler_client() -> Generator[FakeSchedulerClient, None, None]:
    yield FakeSchedulerClient()


app = create_app(initialize_database=False)
app.dependency_overrides[get_session] = override_get_session
app.dependency_overrides[get_scheduler_client] = override_get_scheduler_client
client = TestClient(app)


def test_create_task_returns_created_record() -> None:
    response = client.post(
        "/api/v1/tasks",
        json={
            "latitude": 40.7128,
            "longitude": -74.0060,
            "priority": "high",
            "requested_for": "2026-04-18T14:00:00Z",
        },
    )

    body = response.json()

    assert response.status_code == 201
    assert UUID(body["id"])
    assert body["decision"] == "accepted"
    assert body["decision_reason"] == "Accepted for execution."


def test_get_task_returns_persisted_record() -> None:
    create_response = client.post(
        "/api/v1/tasks",
        json={
            "latitude": 48.8566,
            "longitude": 2.3522,
            "priority": "low",
            "requested_for": "2026-04-19T14:00:00Z",
        },
    )
    task_id = create_response.json()["id"]

    response = client.get(f"/api/v1/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["decision"] == "queued"


def test_list_tasks_returns_created_tasks_in_descending_order() -> None:
    first_response = client.post(
        "/api/v1/tasks",
        json={
            "latitude": 48.8566,
            "longitude": 2.3522,
            "priority": "high",
            "requested_for": "2026-04-19T14:00:00Z",
        },
    )
    second_response = client.post(
        "/api/v1/tasks",
        json={
            "latitude": 34.0522,
            "longitude": -118.2437,
            "priority": "low",
            "requested_for": "2026-04-20T14:00:00Z",
        },
    )

    response = client.get("/api/v1/tasks?limit=10")

    body = response.json()

    assert response.status_code == 200
    assert [item["id"] for item in body[:2]] == [
        second_response.json()["id"],
        first_response.json()["id"],
    ]


def test_create_task_rejects_invalid_payload() -> None:
    response = client.post(
        "/api/v1/tasks",
        json={
            "latitude": 120.0,
            "longitude": 10.0,
            "priority": "high",
            "requested_for": "2026-04-18T14:00:00Z",
        },
    )

    assert response.status_code == 422


def test_get_task_returns_404_for_unknown_id() -> None:
    response = client.get("/api/v1/tasks/6e0c4bf1-9a1d-4e95-a9cb-e2da5e2eb111")

    assert response.status_code == 404
