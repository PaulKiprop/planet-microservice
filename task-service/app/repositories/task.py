from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task


class TaskRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, task: Task) -> Task:
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def get_by_id(self, task_id: UUID) -> Task | None:
        return self.session.get(Task, str(task_id))

    def list_recent(self, limit: int = 50) -> list[Task]:
        statement = select(Task).order_by(Task.created_at.desc()).limit(limit)
        return list(self.session.scalars(statement))
