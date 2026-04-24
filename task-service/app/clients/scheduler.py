from __future__ import annotations

import httpx

from app.schemas.task import ScheduleDecisionPayload, SchedulerRequestPayload


class SchedulerClientError(Exception):
    """Raised when the scheduler service cannot be reached or returns an invalid response."""


class SchedulerClient:
    def __init__(self, base_url: str, timeout_seconds: float) -> None:
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"),
            timeout=timeout_seconds,
        )

    def evaluate(self, payload: SchedulerRequestPayload) -> ScheduleDecisionPayload:
        try:
            response = self._client.post(
                "/api/v1/schedule",
                json=payload.model_dump(mode="json"),
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise SchedulerClientError("Failed to obtain scheduling decision.") from exc

        try:
            return ScheduleDecisionPayload.model_validate(response.json())
        except Exception as exc:  # pragma: no cover - defensive parsing path
            raise SchedulerClientError("Scheduler returned an invalid response.") from exc

    def close(self) -> None:
        self._client.close()
