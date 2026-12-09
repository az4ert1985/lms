from collections.abc import Generator

import pytest
from app.database import Base, get_db
from app.main import create_app
from app.models import Department, Faculty
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture
def test_engine() -> Generator[Engine, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine: Engine) -> Generator[Session, None, None]:
    testing_session = sessionmaker(
        bind=test_engine,
        class_=Session,
        expire_on_commit=False,
    )

    with testing_session() as session:
        yield session


@pytest.fixture
def department(db_session: Session) -> Department:
    faculty = Faculty(
        name="Test Faculty",
        description="Faculty for integration tests",
    )

    db_session.add(faculty)
    db_session.flush()

    department = Department(
        faculty_id=faculty.id,
        name="Computer Science",
        description="Department for integration tests",
    )

    db_session.add(department)
    db_session.commit()
    db_session.refresh(department)

    return department


@pytest.fixture
def client(test_engine: Engine) -> Generator[TestClient, None, None]:
    """Provide a FastAPI test client with an overridden database."""
    testing_session = sessionmaker(
        bind=test_engine,
        class_=Session,
        expire_on_commit=False,
    )

    application = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        with testing_session() as session:
            yield session

    application.dependency_overrides[get_db] = override_get_db

    with TestClient(application) as test_client:
        yield test_client

    application.dependency_overrides.clear()
