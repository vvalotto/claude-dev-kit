"""Task schemas for request and response validation."""

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    """Body for creating a task."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Comprar leche",
                "description": "Ir al supermercado y comprar leche",
            }
        }
    )

    title: str = Field(min_length=1, max_length=200, description="Task title")
    description: str | None = Field(None, max_length=1000, description="Task description")


class TaskUpdate(BaseModel):
    """Body for replacing a task (PUT): what is left out goes back to its default."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"title": "Comprar leche y pan", "completed": True}
        }
    )

    title: str = Field(min_length=1, max_length=200, description="Task title")
    description: str | None = Field(None, max_length=1000, description="Task description")
    completed: bool = Field(False, description="Task completion status")


class TaskResponse(BaseModel):
    """A task as the API returns it."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    completed: bool


class TaskPage(BaseModel):
    """One page of tasks."""

    items: list[TaskResponse]
    total: int
    skip: int
    limit: int
