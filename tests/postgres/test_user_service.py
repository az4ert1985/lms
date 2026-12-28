import pytest
from app.exceptions import UserAlreadyExistsError, UserNotFoundError
from app.schemas.user import UserCreate, UserUpdate
from app.services.user import UserService
from sqlalchemy.orm import Session

pytestmark = pytest.mark.postgres


def test_postgres_service_commits_and_reads_user(postgres_session: Session) -> None:
    service = UserService(postgres_session)
    data = UserCreate(
        email="service@example.com",
        first_name="Service",
        last_name="Test",
    )

    created = service.create(data)

    assert created.id is not None
    assert service.get_by_email(str(data.email)).id == created.id
    assert service.get_by_id(created.id).email == str(data.email)


def test_postgres_service_rejects_duplicate_email(
    postgres_session: Session,
) -> None:
    service = UserService(postgres_session)
    data = UserCreate(
        email="duplicate@example.com",
        first_name="Duplicate",
        last_name="User",
    )
    service.create(data)

    with pytest.raises(UserAlreadyExistsError):
        service.create(data)

    assert len(service.get_all()) == 1


def test_postgres_service_update_and_delete(postgres_session: Session) -> None:
    service = UserService(postgres_session)
    created = service.create(
        UserCreate(
            email="update@example.com",
            first_name="Before",
            last_name="Update",
        )
    )

    updated = service.update(created.id, UserUpdate(first_name="After"))
    assert updated.first_name == "After"

    service.delete(created.id)
    with pytest.raises(UserNotFoundError):
        service.get_by_id(created.id)
