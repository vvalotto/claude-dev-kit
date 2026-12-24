"""FastAPI TODO API - Main application."""

from fastapi import FastAPI

from app.api.tasks.router import router as tasks_router
from app.core.exception_handlers import register_exception_handlers

app = FastAPI(
    title="TODO API",
    description="Simple TODO API built with FastAPI",
    version="1.0.0",
)

register_exception_handlers(app)
app.include_router(tasks_router, prefix="/api/v1")


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    """Return a welcome message and where to find the docs."""
    return {
        "message": "Welcome to TODO API",
        "docs": "/docs",
        "version": "1.0.0",
    }
