from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.clients.scheduler import SchedulerClientError
from app.schemas.task import (
    ScheduleDecision,
    ScheduleDecisionPayload,
    TaskCreateRequest,
)
from app.services.tasking import TaskNotFoundError, TaskService


class FakeTask:
    def __init__(self, **kwargs) -> None:
        self.__dict__.update(kwargs)


class FakeRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, FakeTask] = {}

    def create(self, task):
        created = FakeTask(
            id=uuid4(),
            latitude=task.latitude,
            longitude=task.longitude,
            priority=task.priority,
            requested_for=task.requested_for,
            decision=task.decision,
            decision_reason=task.decision_reason,
            scheduled_window_start=task.scheduled_window_start,
            scheduled_window_end=task.scheduled_window_end,
            created_at=datetime(2026, 4, 18, 9, 0, tzinfo=UTC),
            updated_at=datetime(2026, 4, 18, 9, 0, tzinfo=UTC),
        )
        self.items[created.id] = created
        return created

    def get_by_id(self, task_id: UUID):
        return self.items.get(task_id)

    def list_recent(self, limit: int = 50):
        items = list(self.items.values())
        return list(reversed(items))[:limit]


class FakeSchedulerClient:
    def evaluate(self, _payload):
        return ScheduleDecisionPayload(
            decision=ScheduleDecision.ACCEPTED,
            reason="Accepted by fake scheduler.",
            scheduled_window_start=datetime(2026, 4, 18, 12, 0, tzinfo=UTC),
            scheduled_window_end=datetime(2026, 4, 18, 12, 30, tzinfo=UTC),
        )


class FailingSchedulerClient:
    def evaluate(self, _payload):
        raise SchedulerClientError("boom")


def build_payload() -> TaskCreateRequest:
    return TaskCreateRequest(
        latitude=52.52,
        longitude=13.405,
        priority="high",
        requested_for=datetime(2026, 4, 18, 12, 0, tzinfo=UTC),
    )


def test_create_task_persists_scheduler_decision() -> None:
    service = TaskService(
        repository=FakeRepository(),
        scheduler_client=FakeSchedulerClient(),
    )

    result = service.create_task(build_payload())

    assert result.decision is ScheduleDecision.ACCEPTED
    assert result.decision_reason == "Accepted by fake scheduler."
    assert result.scheduled_window_start is not None


def test_get_task_returns_existing_record() -> None:
    repository = FakeRepository()
    service = TaskService(
        repository=repository,
        scheduler_client=FakeSchedulerClient(),
    )
    created = service.create_task(build_payload())

    result = service.get_task(created.id)

    assert result.id == created.id
    assert result.priority == created.priority


def test_list_tasks_returns_recent_records() -> None:
    repository = FakeRepository()
    service = TaskService(
        repository=repository,
        scheduler_client=FakeSchedulerClient(),
    )
    first = service.create_task(build_payload())
    second = service.create_task(
        TaskCreateRequest(
            latitude=40.7128,
            longitude=-74.0060,
            priority="low",
            requested_for=datetime(2026, 4, 19, 12, 0, tzinfo=UTC),
        )
    )

    result = service.list_tasks(limit=10)

    assert [item.id for item in result] == [second.id, first.id]


def test_get_task_raises_for_missing_record() -> None:
    service = TaskService(
        repository=FakeRepository(),
        scheduler_client=FakeSchedulerClient(),
    )

    missing_id = uuid4()

    try:
        service.get_task(missing_id)
    except TaskNotFoundError as exc:
        assert str(missing_id) in str(exc)
    else:  # pragma: no cover
        raise AssertionError("TaskNotFoundError was not raised")


def test_create_task_raises_when_scheduler_is_unavailable() -> None:
    service = TaskService(
        repository=FakeRepository(),
        scheduler_client=FailingSchedulerClient(),
    )

    try:
        service.create_task(build_payload())
    except Exception as exc:
        assert getattr(exc, "status_code", None) == 503
    else:  # pragma: no cover
        raise AssertionError("Expected HTTPException for scheduler outage")
