from collections.abc import Iterator

import pytest
from app.config import get_settings
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session


@pytest.fixture(scope="session")
def postgres_engine() -> Iterator[Engine]:
    settings = get_settings()

    if settings.app_env != "test":
        raise RuntimeError("PostgreSQL tests require APP_ENV=test")
    if settings.database_url is None:
        raise RuntimeError("Test DATABASE_URL is not configured")
    if not settings.database_url.startswith("postgresql"):
        raise RuntimeError("PostgreSQL tests require a PostgreSQL DATABASE_URL")

    engine = create_engine(settings.database_url, pool_pre_ping=True)

    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def postgres_session(postgres_engine: Engine) -> Iterator[Session]:
    """Isolate each test in an outer transaction rolled back at teardown."""
    with postgres_engine.connect() as connection:
        transaction = connection.begin()
        session = Session(
            bind=connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

        try:
            yield session
        finally:
            session.close()
            transaction.rollback()
