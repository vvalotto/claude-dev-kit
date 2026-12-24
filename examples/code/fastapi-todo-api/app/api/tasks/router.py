"""Task endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.api.tasks.dependencies import get_task_service
from app.api.tasks.schemas import TaskCreate, TaskPage, TaskResponse, TaskUpdate
from app.api.tasks.service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks"])

ServiceDep = Annotated[TaskService, Depends(get_task_service)]


@router.get("", response_model=TaskPage, summary="List tasks")
async def list_tasks(
    service: ServiceDep,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
) -> TaskPage:
    """Return a page of tasks."""
    return await service.list_tasks(skip, limit)


@router.get("/{task_id}", response_model=TaskResponse, summary="Get task by ID")
async def get_task(task_id: int, service: ServiceDep) -> TaskResponse:
    """Return a task, or 404 if it does not exist."""
    return await service.get_task(task_id)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create task",
)
async def create_task(data: TaskCreate, service: ServiceDep) -> TaskResponse:
    """Create a task."""
    return await service.create_task(data)


@router.put("/{task_id}", response_model=TaskResponse, summary="Replace task")
async def update_task(task_id: int, data: TaskUpdate, service: ServiceDep) -> TaskResponse:
    """Replace the data of a task, or 404 if it does not exist."""
    return await service.update_task(task_id, data)


@router.delete(
    "/{task_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete task"
)
async def delete_task(task_id: int, service: ServiceDep) -> None:
    """Delete a task, or 404 if it does not exist."""
    await service.delete_task(task_id)
