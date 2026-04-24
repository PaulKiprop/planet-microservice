from uuid import UUID

from fastapi import HTTPException, status

from app.clients.scheduler import SchedulerClient, SchedulerClientError
from app.models.task import Task
from app.repositories.task import TaskRepository
from app.schemas.task import (
    ScheduleDecisionPayload,
    SchedulerRequestPayload,
    TaskCreateRequest,
    TaskReadResponse,
)


class TaskNotFoundError(Exception):
    """Raised when a task record does not exist."""


class TaskService:
    def __init__(
        self,
        repository: TaskRepository,
        scheduler_client: SchedulerClient,
    ) -> None:
        self.repository = repository
        self.scheduler_client = scheduler_client

    def create_task(self, payload: TaskCreateRequest) -> TaskReadResponse:
        scheduler_payload = SchedulerRequestPayload.model_validate(
            payload.model_dump()
        )

        try:
            decision = self.scheduler_client.evaluate(scheduler_payload)
        except SchedulerClientError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Scheduler service is unavailable.",
            ) from exc

        task = self.repository.create(self._build_task(payload, decision))
        return TaskReadResponse.model_validate(task)

    def get_task(self, task_id: UUID) -> TaskReadResponse:
        task = self.repository.get_by_id(task_id)
        if task is None:
            raise TaskNotFoundError(f"Task {task_id} was not found.")
        return TaskReadResponse.model_validate(task)

    def list_tasks(self, limit: int = 50) -> list[TaskReadResponse]:
        tasks = self.repository.list_recent(limit=limit)
        return [TaskReadResponse.model_validate(task) for task in tasks]

    @staticmethod
    def _build_task(
        payload: TaskCreateRequest,
        decision: ScheduleDecisionPayload,
    ) -> Task:
        return Task(
            latitude=payload.latitude,
            longitude=payload.longitude,
            priority=payload.priority,
            requested_for=payload.requested_for,
            decision=decision.decision,
            decision_reason=decision.reason,
            scheduled_window_start=decision.scheduled_window_start,
            scheduled_window_end=decision.scheduled_window_end,
        )
