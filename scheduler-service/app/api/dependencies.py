from fastapi import Depends

from app.core.config import Settings, get_settings
from app.domain.scheduler import SchedulerService, utc_now


def get_scheduler_service(
    settings: Settings = Depends(get_settings),
) -> SchedulerService:
    return SchedulerService(settings=settings, clock=utc_now)
