"""Integration tests for TaskRepository on a real SQLite database."""

import pytest

from app.api.tasks.models import Task
from app.api.tasks.repository import TaskRepository


@pytest.fixture
def repository(db_session):
    """Repository on the test session."""
    return TaskRepository(db_session)


def _task(title: str) -> Task:
    return Task(title=title, description=None, completed=False)


async def test_add_assigns_an_id(repository):
    """The database gives the ID."""
    task = await repository.add(_task("Buy milk"))

    assert task.id == 1
    assert await repository.get(1) is task


async def test_list_page_and_count(repository):
    """The page is ordered and does not change the total."""
    for title in ("a", "b", "c"):
        await repository.add(_task(title))

    page = await repository.list_page(skip=1, limit=1)

    assert [task.title for task in page] == ["b"]
    assert await repository.count() == 3


async def test_update_and_delete(repository):
    """Changes are visible inside the transaction."""
    task = await repository.add(_task("Buy milk"))

    assert (await repository.update(task, completed=True)).completed is True

    await repository.delete(task)
    assert await repository.get(1) is None


async def test_repository_does_not_commit(repository, session_factory):
    """Another session sees nothing until the owner of the transaction commits."""
    await repository.add(_task("Buy milk"))

    async with session_factory() as other_session:
        assert await TaskRepository(other_session).count() == 0
