import pytest
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from sqlalchemy.orm import Session

pytestmark = pytest.mark.postgres


def test_postgres_repository_create_and_read_user(
    postgres_session: Session,
) -> None:
    repository = UserRepository(postgres_session)

    user = repository.create(
        UserCreate(
            email="repository@example.com",
            first_name="Test",
            last_name="User",
        )
    )

    by_id = repository.get_by_id(user.id)
    by_email = repository.get_by_email("repository@example.com")

    assert by_id is not None
    assert by_email is not None
    assert by_id.id == by_email.id == user.id
    assert by_id.created_at.tzinfo is not None
    assert by_id.is_active is True


def test_postgres_repository_list_update_and_delete_user(
    postgres_session: Session,
) -> None:
    repository = UserRepository(postgres_session)
    first = repository.create(
        UserCreate(
            email="first@example.com",
            first_name="First",
            last_name="User",
        )
    )
    second = repository.create(
        UserCreate(
            email="second@example.com",
            first_name="Second",
            last_name="User",
        )
    )

    assert [user.id for user in repository.get_all()] == [first.id, second.id]
    assert [user.id for user in repository.get_all(offset=1, limit=1)] == [second.id]

    updated = repository.update(first, UserUpdate(first_name="Updated"))
    assert updated.first_name == "Updated"

    repository.delete(second)
    assert repository.get_by_id(second.id) is None
