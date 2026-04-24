from collections.abc import AsyncIterator

from fastapi import Depends

from app.clients.task_service import TaskServiceClient
from app.core.config import Settings, get_settings


async def get_task_service_client(
    settings: Settings = Depends(get_settings),
) -> AsyncIterator[TaskServiceClient]:
    yield TaskServiceClient(base_url=settings.task_service_url)
