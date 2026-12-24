"""Business logic for tasks."""

from app.api.tasks.exceptions import TaskNotFoundError
from app.api.tasks.models import Task
from app.api.tasks.repository import TaskRepository
from app.api.tasks.schemas import TaskCreate, TaskPage, TaskResponse, TaskUpdate


class TaskService:
    """Use cases of the tasks feature. Knows nothing about HTTP."""

    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    async def create_task(self, data: TaskCreate) -> TaskResponse:
        """Create a pending task."""
        task = await self._repository.add(Task(**data.model_dump(), completed=False))
        return TaskResponse.model_validate(task)

    async def list_tasks(self, skip: int, limit: int) -> TaskPage:
        """Return a page of tasks and the total."""
        tasks = await self._repository.list_page(skip, limit)
        return TaskPage(
            items=[TaskResponse.model_validate(task) for task in tasks],
            total=await self._repository.count(),
            skip=skip,
            limit=limit,
        )

    async def get_task(self, task_id: int) -> TaskResponse:
        """Return a task.

        Raises:
            TaskNotFoundError: If the task does not exist.
        """
        return TaskResponse.model_validate(await self._find(task_id))

    async def update_task(self, task_id: int, data: TaskUpdate) -> TaskResponse:
        """Replace the data of a task.

        Raises:
            TaskNotFoundError: If the task does not exist.
        """
        task = await self._repository.update(await self._find(task_id), **data.model_dump())
        return TaskResponse.model_validate(task)

    async def delete_task(self, task_id: int) -> None:
        """Delete a task.

        Raises:
            TaskNotFoundError: If the task does not exist.
        """
        await self._repository.delete(await self._find(task_id))

    async def _find(self, task_id: int) -> Task:
        task = await self._repository.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task
