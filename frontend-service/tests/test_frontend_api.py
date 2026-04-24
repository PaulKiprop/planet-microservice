from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.api.dependencies import get_task_service_client
from app.main import create_app
from app.schemas.task import FrontendTaskCreateRequest, TaskReadResponse


class FakeTaskServiceClient:
    async def list_tasks(self, limit: int = 50) -> list[TaskReadResponse]:
        return [
            TaskReadResponse(
                id="84d95c01-bf8e-4107-8388-7b3ec86f4557",
                latitude=52.52,
                longitude=13.405,
                priority="high",
                requested_for=datetime(2026, 4, 23, 12, 0, tzinfo=UTC),
                decision="accepted",
                decision_reason="Accepted for execution.",
                scheduled_window_start=datetime(2026, 4, 23, 11, 45, tzinfo=UTC),
                scheduled_window_end=datetime(2026, 4, 23, 12, 15, tzinfo=UTC),
                created_at=datetime(2026, 4, 23, 9, 0, tzinfo=UTC),
                updated_at=datetime(2026, 4, 23, 9, 0, tzinfo=UTC),
            )
        ]

    async def create_task(
        self,
        payload: FrontendTaskCreateRequest,
    ) -> TaskReadResponse:
        return TaskReadResponse(
            id="84d95c01-bf8e-4107-8388-7b3ec86f4557",
            latitude=payload.latitude,
            longitude=payload.longitude,
            priority=payload.priority,
            requested_for=payload.requested_for,
            decision="accepted",
            decision_reason="Accepted for execution.",
            scheduled_window_start=datetime(2026, 4, 23, 11, 45, tzinfo=UTC),
            scheduled_window_end=datetime(2026, 4, 23, 12, 15, tzinfo=UTC),
            created_at=datetime(2026, 4, 23, 9, 0, tzinfo=UTC),
            updated_at=datetime(2026, 4, 23, 9, 0, tzinfo=UTC),
        )


async def override_get_task_service_client():
    yield FakeTaskServiceClient()


app = create_app()
app.dependency_overrides[get_task_service_client] = override_get_task_service_client
client = TestClient(app)


def test_index_page_is_served() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Orbital Tasking Console" in response.text


def test_healthcheck_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_tasks_returns_proxy_payload() -> None:
    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.json()[0]["decision"] == "accepted"


def test_create_task_returns_created_payload() -> None:
    response = client.post(
        "/api/tasks",
        json={
            "latitude": 52.52,
            "longitude": 13.405,
            "priority": "high",
            "requested_for": "2026-04-23T12:00:00Z",
        },
    )

    assert response.status_code == 201
    assert response.json()["decision"] == "accepted"
