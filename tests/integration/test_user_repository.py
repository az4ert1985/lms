from collections.abc import Iterator

import pytest
from app.config import get_settings
from app.database.base import Base
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture
def postgres_session() -> Iterator[Session]:
    settings = get_settings()
    if settings.app_env != "test":
        raise RuntimeError("Integration tests require test environment")
    if settings.database_url is None:
        raise RuntimeError("Test DATABASE_URL is not configured")
    url = settings.database_url
    engine = create_engine(url)

    with engine.connect() as connection:
        transaction = connection.begin()

        Base.metadata.create_all(connection)

        try:
            with Session(bind=connection) as session:
                yield session
        finally:
            transaction.rollback()

    engine.dispose()


def test_postgres_create_and_read_user(
    postgres_session: Session,
) -> None:
    repository = UserRepository(postgres_session)

    user = repository.create(
        UserCreate(
            email="integration@example.com",
            first_name="Test",
            last_name="User",
        )
    )

    result = repository.get_by_id(user.id)

    assert result is not None
    assert result.email == "integration@example.com"
