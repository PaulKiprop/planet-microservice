from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Callable

from app.core.config import Settings
from app.schemas.tasking import ScheduleDecision, ScheduleRequest, ScheduleResponse


Clock = Callable[[], datetime]


@dataclass(slots=True)
class SchedulerService:
    settings: Settings
    clock: Clock

    def evaluate(self, request: ScheduleRequest) -> ScheduleResponse:
        now = self.clock().astimezone(UTC)
        requested_for = request.requested_for.astimezone(UTC)
        lead_time = requested_for - now

        if abs(request.latitude) > self.settings.serviceable_latitude_limit:
            return ScheduleResponse(
                decision=ScheduleDecision.REJECTED,
                reason="Location is outside the serviceable latitude range.",
            )

        if lead_time < timedelta(hours=2):
            return ScheduleResponse(
                decision=ScheduleDecision.REJECTED,
                reason="Tasking requests require at least 2 hours of lead time.",
            )

        if request.priority == "low" and lead_time < timedelta(hours=24):
            return ScheduleResponse(
                decision=ScheduleDecision.QUEUED,
                reason="Low-priority request queued because lead time is under 24 hours.",
            )

        if request.priority == "medium" and lead_time < timedelta(hours=6):
            return ScheduleResponse(
                decision=ScheduleDecision.QUEUED,
                reason="Medium-priority request queued because lead time is under 6 hours.",
            )

        window_start = requested_for - timedelta(
            minutes=self.settings.accepted_window_minutes // 2
        )
        window_end = requested_for + timedelta(
            minutes=self.settings.accepted_window_minutes // 2
        )

        return ScheduleResponse(
            decision=ScheduleDecision.ACCEPTED,
            reason="Request fits current scheduling constraints.",
            scheduled_window_start=window_start,
            scheduled_window_end=window_end,
        )


def utc_now() -> datetime:
    return datetime.now(UTC)
