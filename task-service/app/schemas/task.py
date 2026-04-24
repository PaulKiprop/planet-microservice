from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ScheduleDecision(str, Enum):
    ACCEPTED = "accepted"
    QUEUED = "queued"
    REJECTED = "rejected"


class TaskCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    priority: TaskPriority
    requested_for: datetime

    @field_validator("requested_for")
    @classmethod
    def ensure_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("requested_for must include timezone information")
        return value.astimezone(UTC)


class SchedulerRequestPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latitude: float
    longitude: float
    priority: TaskPriority
    requested_for: datetime


class ScheduleDecisionPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: ScheduleDecision
    reason: str
    scheduled_window_start: datetime | None = None
    scheduled_window_end: datetime | None = None


class TaskReadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    latitude: float
    longitude: float
    priority: TaskPriority
    requested_for: datetime
    decision: ScheduleDecision
    decision_reason: str
    scheduled_window_start: datetime | None
    scheduled_window_end: datetime | None
    created_at: datetime
    updated_at: datetime
