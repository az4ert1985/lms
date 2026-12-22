from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate


def test_create_user(
    repository: UserRepository,
    user_data: UserCreate,
) -> None:
    user = repository.create(user_data)

    assert user.id is not None
    assert user.email == user_data.email
    assert user.is_active is True


def test_get_by_id(
    repository: UserRepository,
    user_data: UserCreate,
) -> None:
    user = repository.create(user_data)

    result = repository.get_by_id(user.id)

    assert result is not None
    assert result.id == user.id


def test_get_by_id_not_found(
    repository: UserRepository,
) -> None:
    assert repository.get_by_id(999) is None


def test_get_by_email(
    repository: UserRepository,
    user_data: UserCreate,
) -> None:
    user = repository.create(user_data)

    result = repository.get_by_email(user.email)

    assert result is not None
    assert result.id == user.id


def test_get_by_email_not_found(
    repository: UserRepository,
) -> None:
    assert repository.get_by_email("missing@example.com") is None


def test_get_all(
    repository: UserRepository,
    user_data: UserCreate,
) -> None:
    repository.create(user_data)

    users = repository.get_all()

    assert len(users) == 1


def test_update_user(
    repository: UserRepository,
    user_data: UserCreate,
) -> None:
    user = repository.create(user_data)

    result = repository.update(
        user,
        UserUpdate(first_name="Olena"),
    )

    assert result.first_name == "Olena"
    assert result.last_name == "Petrenko"


def test_delete_user(
    repository: UserRepository,
    user_data: UserCreate,
) -> None:
    user = repository.create(user_data)
    user_id = user.id

    repository.delete(user)

    assert repository.get_by_id(user_id) is None
