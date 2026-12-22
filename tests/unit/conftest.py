from collections.abc import Iterator

import pytest
from app.database import Base
from app.repositories import UserRepository
from app.schemas import UserCreate
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine("sqlite+pysqlite:///:memory:")

    Base.metadata.create_all(engine)

    with Session(engine) as db:
        yield db

    engine.dispose()


@pytest.fixture
def repository(session: Session) -> UserRepository:
    return UserRepository(session)


@pytest.fixture
def user_data() -> UserCreate:
    return UserCreate(
        email="student@example.com",
        first_name="Ivan",
        last_name="Petrenko",
    )
