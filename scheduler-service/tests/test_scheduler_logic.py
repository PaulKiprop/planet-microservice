from datetime import UTC, datetime, timedelta

from app.core.config import Settings
from app.domain.scheduler import SchedulerService
from app.schemas.tasking import ScheduleDecision, ScheduleRequest


FIXED_NOW = datetime(2026, 4, 18, 9, 0, tzinfo=UTC)


def build_service() -> SchedulerService:
    return SchedulerService(settings=Settings(), clock=lambda: FIXED_NOW)


def test_high_priority_request_is_accepted() -> None:
    service = build_service()
    payload = ScheduleRequest(
        latitude=48.8566,
        longitude=2.3522,
        priority="high",
        requested_for=FIXED_NOW + timedelta(hours=3),
    )

    result = service.evaluate(payload)

    assert result.decision is ScheduleDecision.ACCEPTED
    assert result.scheduled_window_start is not None
    assert result.scheduled_window_end is not None


def test_low_priority_short_notice_request_is_queued() -> None:
    service = build_service()
    payload = ScheduleRequest(
        latitude=34.0522,
        longitude=-118.2437,
        priority="low",
        requested_for=FIXED_NOW + timedelta(hours=12),
    )

    result = service.evaluate(payload)

    assert result.decision is ScheduleDecision.QUEUED
    assert "24 hours" in result.reason


def test_location_outside_service_range_is_rejected() -> None:
    service = build_service()
    payload = ScheduleRequest(
        latitude=86.0,
        longitude=10.0,
        priority="high",
        requested_for=FIXED_NOW + timedelta(hours=5),
    )

    result = service.evaluate(payload)

    assert result.decision is ScheduleDecision.REJECTED
    assert "serviceable latitude range" in result.reason


def test_request_with_insufficient_lead_time_is_rejected() -> None:
    service = build_service()
    payload = ScheduleRequest(
        latitude=10.0,
        longitude=10.0,
        priority="medium",
        requested_for=FIXED_NOW + timedelta(minutes=30),
    )

    result = service.evaluate(payload)

    assert result.decision is ScheduleDecision.REJECTED
    assert "2 hours" in result.reason
