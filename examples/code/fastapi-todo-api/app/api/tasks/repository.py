"""Data access for tasks."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.tasks.models import Task


class TaskRepository:
    """Reads and writes tasks. Never commits: get_db owns the transaction."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, task: Task) -> Task:
        """Store a new task and return it with its ID."""
        self._session.add(task)
        await self._session.flush()
        return task

    async def get(self, task_id: int) -> Task | None:
        """Return the task, or None if it does not exist."""
        return await self._session.get(Task, task_id)

    async def list_page(self, skip: int, limit: int) -> list[Task]:
        """Return a page of tasks ordered by ID."""
        result = await self._session.scalars(
            select(Task).order_by(Task.id).offset(skip).limit(limit)
        )
        return list(result)

    async def count(self) -> int:
        """Return how many tasks there are."""
        return await self._session.scalar(select(func.count()).select_from(Task)) or 0

    async def update(self, task: Task, **values: object) -> Task:
        """Write new values on a stored task."""
        for name, value in values.items():
            setattr(task, name, value)
        await self._session.flush()
        return task

    async def delete(self, task: Task) -> None:
        """Remove a stored task."""
        await self._session.delete(task)
        await self._session.flush()
