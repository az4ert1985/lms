import pytest
from app.database import Base, get_db
from app.main import create_app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture
def test_engine():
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
def db_session(test_engine):
    testing_session = sessionmaker(
        bind=test_engine,
        class_=Session,
        expire_on_commit=False,
    )

    with testing_session() as session:
        yield session


@pytest.fixture
def client(test_engine):
    testing_session = sessionmaker(
        bind=test_engine,
        class_=Session,
        expire_on_commit=False,
    )

    application = create_app()

    def override_get_db():
        with testing_session() as session:
            yield session

    application.dependency_overrides[get_db] = override_get_db

    with TestClient(application) as test_client:
        yield test_client

    application.dependency_overrides.clear()
