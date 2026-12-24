"""Unit tests for TaskService, with a double of its repository."""

from unittest.mock import create_autospec

import pytest

from app.api.tasks.exceptions import TaskNotFoundError
from app.api.tasks.models import Task
from app.api.tasks.repository import TaskRepository
from app.api.tasks.schemas import TaskCreate, TaskPage, TaskResponse, TaskUpdate
from app.api.tasks.service import TaskService


@pytest.fixture
def repository():
    """Double of the repository."""
    return create_autospec(TaskRepository, instance=True)


@pytest.fixture
def service(repository):
    """Service under test."""
    return TaskService(repository)


def _task(**overrides) -> Task:
    values = {"id": 1, "title": "Buy milk", "description": None, "completed": False}
    return Task(**(values | overrides))


async def test_create_task_stores_it_as_pending(service, repository):
    """A new task starts as not completed."""

    async def assign_id(task):
        task.id = 1
        return task

    repository.add.side_effect = assign_id

    created = await service.create_task(TaskCreate(title="Buy milk", description="2 l"))

    assert created == TaskResponse(id=1, title="Buy milk", description="2 l", completed=False)


async def test_list_tasks_returns_page_and_total(service, repository):
    """The page carries the requested window and the total."""
    repository.list_page.return_value = [_task(id=3)]
    repository.count.return_value = 7

    page = await service.list_tasks(skip=2, limit=1)

    repository.list_page.assert_awaited_once_with(2, 1)
    assert page == TaskPage(
        items=[TaskResponse.model_validate(_task(id=3))], total=7, skip=2, limit=1
    )


async def test_get_task(service, repository):
    """An existing task is returned as a schema, not as an ORM model."""
    repository.get.return_value = _task()

    assert isinstance(await service.get_task(1), TaskResponse)


async def test_update_task_replaces_every_field(service, repository):
    """What the body leaves out goes back to its default."""
    stored = _task(description="2 l", completed=True)
    repository.get.return_value = stored
    repository.update.return_value = stored

    await service.update_task(1, TaskUpdate(title="Buy bread"))

    repository.update.assert_awaited_once_with(
        stored, title="Buy bread", description=None, completed=False
    )


async def test_delete_task(service, repository):
    """The stored task is the one deleted."""
    stored = _task()
    repository.get.return_value = stored

    await service.delete_task(1)

    repository.delete.assert_awaited_once_with(stored)


@pytest.mark.parametrize(
    "use_case",
    [
        lambda service: service.get_task(999),
        lambda service: service.update_task(999, TaskUpdate(title="x")),
        lambda service: service.delete_task(999),
    ],
    ids=["get", "update", "delete"],
)
async def test_missing_task_raises_not_found(service, repository, use_case):
    """Every use case that needs a task fails with the feature exception."""
    repository.get.return_value = None

    with pytest.raises(TaskNotFoundError, match="999 not found"):
        await use_case(service)
