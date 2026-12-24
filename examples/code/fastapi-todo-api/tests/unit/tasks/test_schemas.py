"""Unit tests for the task schemas."""

import pytest
from pydantic import ValidationError

from app.api.tasks.schemas import TaskCreate, TaskUpdate


@pytest.mark.parametrize("schema", [TaskCreate, TaskUpdate])
@pytest.mark.parametrize("length", [1, 200])
def test_title_accepts_its_limits(schema, length):
    """One and 200 characters are valid titles."""
    assert len(schema(title="a" * length).title) == length


@pytest.mark.parametrize("schema", [TaskCreate, TaskUpdate])
@pytest.mark.parametrize("length", [0, 201])
def test_title_rejects_beyond_its_limits(schema, length):
    """Empty and 201 characters are not."""
    with pytest.raises(ValidationError):
        schema(title="a" * length)


def test_title_is_required():
    """There is no task without a title."""
    with pytest.raises(ValidationError):
        TaskCreate()


def test_description_rejects_more_than_1000_characters():
    """The description has a limit too."""
    with pytest.raises(ValidationError):
        TaskCreate(title="a", description="a" * 1001)
