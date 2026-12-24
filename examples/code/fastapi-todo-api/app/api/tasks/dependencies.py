"""Injection chain: get_db -> get_task_repository -> get_task_service."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.tasks.repository import TaskRepository
from app.api.tasks.service import TaskService
from app.db.session import get_db

# scope="function": the commit in get_db runs before the response is sent, so
# the client never gets a 201 for something that failed to be stored.
SessionDep = Annotated[AsyncSession, Depends(get_db, scope="function")]


async def get_task_repository(session: SessionDep) -> TaskRepository:
    """Provide the repository with the session of the request."""
    return TaskRepository(session)


async def get_task_service(
    repository: Annotated[TaskRepository, Depends(get_task_repository)],
) -> TaskService:
    """Provide the service with its repository."""
    return TaskService(repository)
