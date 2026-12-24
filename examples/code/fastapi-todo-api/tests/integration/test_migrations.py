"""The migrations build the same schema the models declare."""

from contextlib import closing
from sqlite3 import connect

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine

from app.db.base import Base


def _config(path) -> Config:
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", f"sqlite+aiosqlite:///{path}")
    return config


def test_migrations_match_the_models(tmp_path):
    """After upgrading there is nothing left to autogenerate."""
    path = tmp_path / "migrated.db"

    command.upgrade(_config(path), "head")

    engine = create_engine(f"sqlite:///{path}")
    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        assert compare_metadata(context, Base.metadata) == []
    engine.dispose()


def test_migrations_can_be_undone(tmp_path):
    """Downgrading to base removes the tables."""
    path = tmp_path / "migrated.db"
    command.upgrade(_config(path), "head")

    command.downgrade(_config(path), "base")

    with closing(connect(path)) as connection:
        tables = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        assert tables.fetchall() == [("alembic_version",)]
