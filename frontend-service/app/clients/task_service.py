from __future__ import annotations

from collections.abc import AsyncIterator

import httpx

from app.schemas.task import FrontendTaskCreateRequest, TaskReadResponse


class TaskServiceClientError(Exception):
    """Raised when the frontend cannot reach task-service."""


class TaskServiceClient:
    def __init__(self, base_url: str, timeout_seconds: float = 5.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds

    async def list_tasks(self, limit: int = 50) -> list[TaskReadResponse]:
        async with self._build_client() as client:
            try:
                response = await client.get("/api/v1/tasks", params={"limit": limit})
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise TaskServiceClientError("Failed to load tasks.") from exc
        return [TaskReadResponse.model_validate(item) for item in response.json()]

    async def create_task(
        self,
        payload: FrontendTaskCreateRequest,
    ) -> TaskReadResponse:
        async with self._build_client() as client:
            try:
                response = await client.post(
                    "/api/v1/tasks",
                    json=payload.model_dump(mode="json"),
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                if exc.response.status_code == 422:
                    raise TaskServiceClientError(
                        "Task validation failed. Check the submitted values."
                    ) from exc
                raise TaskServiceClientError("Failed to create task.") from exc
            except httpx.HTTPError as exc:
                raise TaskServiceClientError("Failed to create task.") from exc
        return TaskReadResponse.model_validate(response.json())

    def _build_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=self._base_url, timeout=self._timeout)


async def client_context(client: TaskServiceClient) -> AsyncIterator[TaskServiceClient]:
    yield client
