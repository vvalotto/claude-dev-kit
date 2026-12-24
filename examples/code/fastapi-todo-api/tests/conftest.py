"""Test fixtures: every test runs on its own empty SQLite database."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import NullPool, create_engine
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.main import app


@pytest.fixture
def session_factory(tmp_path):
    """Session factory on a new database with its tables created."""
    path = tmp_path / "test.db"
    sync_engine = create_engine(f"sqlite:///{path}")
    Base.metadata.create_all(sync_engine)
    sync_engine.dispose()

    # NullPool: no connection outlives the event loop that opened it.
    engine = create_async_engine(f"sqlite+aiosqlite:///{path}", poolclass=NullPool)
    return async_sessionmaker(engine, expire_on_commit=False)


@pytest.fixture
async def db_session(session_factory):
    """Session for repository tests."""
    async with session_factory() as session:
        yield session


@pytest.fixture
def client(session_factory, monkeypatch):
    """HTTP client on the real application, with its real get_db."""
    monkeypatch.setattr("app.db.session.SessionLocal", session_factory)
    with TestClient(app) as test_client:
        yield test_client
