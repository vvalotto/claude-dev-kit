"""Translate feature exceptions into HTTP responses."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.api.tasks.exceptions import TaskNotFoundError


async def task_not_found_handler(_request: Request, exc: TaskNotFoundError) -> JSONResponse:
    """Answer 404 when a task does not exist."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)}
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register every feature exception handler in the application."""
    app.add_exception_handler(TaskNotFoundError, task_not_found_handler)
