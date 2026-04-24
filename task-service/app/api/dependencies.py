from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.clients.scheduler import SchedulerClient
from app.core.config import Settings, get_settings
from app.db.session import get_session
from app.repositories.task import TaskRepository
from app.services.tasking import TaskService


def get_scheduler_client(
    settings: Settings = Depends(get_settings),
) -> Generator[SchedulerClient, None, None]:
    client = SchedulerClient(
        base_url=settings.scheduler_service_url,
        timeout_seconds=settings.scheduler_timeout_seconds,
    )
    try:
        yield client
    finally:
        client.close()


def get_task_repository(session: Session = Depends(get_session)) -> TaskRepository:
    return TaskRepository(session=session)


def get_task_service(
    repository: TaskRepository = Depends(get_task_repository),
    scheduler_client: SchedulerClient = Depends(get_scheduler_client),
) -> TaskService:
    return TaskService(repository=repository, scheduler_client=scheduler_client)
