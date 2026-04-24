from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse

from app.api.dependencies import get_task_service_client
from app.clients.task_service import TaskServiceClient, TaskServiceClientError
from app.schemas.task import FrontendTaskCreateRequest, TaskReadResponse

router = APIRouter()


@router.get("/", response_class=FileResponse)
async def index() -> FileResponse:
    static_dir = Path(__file__).resolve().parents[1] / "static"
    return FileResponse(static_dir / "index.html")


@router.get("/health", status_code=status.HTTP_200_OK)
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/api/tasks", response_model=list[TaskReadResponse])
async def list_tasks(
    task_client: TaskServiceClient = Depends(get_task_service_client),
) -> list[TaskReadResponse]:
    try:
        return await task_client.list_tasks()
    except TaskServiceClientError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.post(
    "/api/tasks",
    response_model=TaskReadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    payload: FrontendTaskCreateRequest,
    task_client: TaskServiceClient = Depends(get_task_service_client),
) -> TaskReadResponse:
    try:
        return await task_client.create_task(payload)
    except TaskServiceClientError as exc:
        status_code = (
            status.HTTP_422_UNPROCESSABLE_ENTITY
            if "validation failed" in str(exc).lower()
            else status.HTTP_502_BAD_GATEWAY
        )
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc
