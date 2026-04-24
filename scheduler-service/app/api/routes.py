from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_scheduler_service
from app.domain.scheduler import SchedulerService
from app.schemas.tasking import ScheduleRequest, ScheduleResponse

router = APIRouter(tags=["scheduler"])


@router.get("/health", status_code=status.HTTP_200_OK)
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post(
    "/schedule",
    response_model=ScheduleResponse,
    status_code=status.HTTP_200_OK,
)
def evaluate_schedule(
    payload: ScheduleRequest,
    scheduler_service: SchedulerService = Depends(get_scheduler_service),
) -> ScheduleResponse:
    return scheduler_service.evaluate(payload)
