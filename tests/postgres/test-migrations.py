import pytest
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect
from sqlalchemy.engine import Engine

pytestmark = pytest.mark.postgres


def test_postgres_database_is_at_alembic_head(postgres_engine: Engine) -> None:
    config = Config("alembic.ini")
    scripts = ScriptDirectory.from_config(config)

    with postgres_engine.connect() as connection:
        migration = MigrationContext.configure(connection)

        assert set(migration.get_current_heads()) == set(scripts.get_heads())


def test_postgres_users_table_matches_migrated_schema(
    postgres_engine: Engine,
) -> None:
    with postgres_engine.connect() as connection:
        inspector = inspect(connection)
        columns = {column["name"]: column for column in inspector.get_columns("users")}
        indexes = inspector.get_indexes("users")

    assert {
        "id",
        "email",
        "first_name",
        "last_name",
        "is_active",
        "created_at",
        "updated_at",
    } <= columns.keys()
    assert columns["email"]["nullable"] is False
    assert columns["created_at"]["nullable"] is False
    assert any(
        index["unique"] and index["column_names"] == ["email"] for index in indexes
    )
