"""Async engine and per-request session."""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import DATABASE_URL

engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncIterator[AsyncSession]:
    """Provide a session and own its transaction.

    Commits when the endpoint finishes without errors. If the endpoint
    raises, the commit is skipped and closing the session rolls back.
    """
    async with SessionLocal() as session:
        yield session
        await session.commit()
