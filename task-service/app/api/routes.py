from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import get_task_service
from app.schemas.task import TaskCreateRequest, TaskReadResponse
from app.services.tasking import TaskNotFoundError, TaskService

router = APIRouter(tags=["tasks"])


@router.get("/health", status_code=status.HTTP_200_OK)
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post(
    "/tasks",
    response_model=TaskReadResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    payload: TaskCreateRequest,
    task_service: TaskService = Depends(get_task_service),
) -> TaskReadResponse:
    return task_service.create_task(payload)


@router.get(
    "/tasks",
    response_model=list[TaskReadResponse],
    status_code=status.HTTP_200_OK,
)
def list_tasks(
    limit: int = Query(default=50, ge=1, le=200),
    task_service: TaskService = Depends(get_task_service),
) -> list[TaskReadResponse]:
    return task_service.list_tasks(limit=limit)


@router.get(
    "/tasks/{task_id}",
    response_model=TaskReadResponse,
    status_code=status.HTTP_200_OK,
)
def get_task(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service),
) -> TaskReadResponse:
    try:
        return task_service.get_task(task_id)
    except TaskNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
