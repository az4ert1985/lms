import pytest
from app.exceptions import UserAlreadyExistsError, UserNotFoundError
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.services.user import UserService
from sqlalchemy.orm import Session


def test_create_user_commits_transaction(
    user_service: UserService,
    session: Session,
    user_data: UserCreate,
) -> None:
    user = user_service.create(user_data)

    assert user.id is not None
    assert user.email == str(user_data.email)
    assert user.is_active is True
    assert not session.in_transaction()


def test_create_user_rejects_duplicate_email(
    user_service: UserService,
    session: Session,
    user_data: UserCreate,
) -> None:
    user_service.create(user_data)

    with pytest.raises(UserAlreadyExistsError):
        user_service.create(user_data)

    assert not session.in_transaction()


def test_create_translates_database_unique_constraint(
    user_service: UserService,
    session: Session,
    user_data: UserCreate,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user_service.create(user_data)

    def no_existing_user(email: str) -> User | None:
        return None

    monkeypatch.setattr(
        user_service.repository,
        "get_by_email",
        no_existing_user,
    )

    with pytest.raises(UserAlreadyExistsError):
        user_service.create(user_data)

    assert not session.in_transaction()


def test_get_user_by_id(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    created = user_service.create(user_data)

    user = user_service.get_by_id(created.id)

    assert user.id == created.id


def test_get_user_by_id_raises_when_missing(
    user_service: UserService,
) -> None:
    with pytest.raises(UserNotFoundError) as error:
        user_service.get_by_id(404)

    assert error.value.identifier == 404


def test_get_user_by_email(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    created = user_service.create(user_data)

    user = user_service.get_by_email(str(user_data.email))

    assert user.id == created.id


def test_get_user_by_email_raises_when_missing(
    user_service: UserService,
) -> None:
    with pytest.raises(UserNotFoundError) as error:
        user_service.get_by_email("missing@example.com")

    assert error.value.identifier == "missing@example.com"


def test_get_all_users(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    user_service.create(user_data)

    users = user_service.get_all()

    assert len(users) == 1


@pytest.mark.parametrize(
    ("offset", "limit"),
    [(-1, 10), (0, 0), (0, 101)],
)
def test_get_all_rejects_invalid_pagination(
    user_service: UserService,
    offset: int,
    limit: int,
) -> None:
    with pytest.raises(ValueError):
        user_service.get_all(offset=offset, limit=limit)


def test_update_user(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    created = user_service.create(user_data)

    updated = user_service.update(
        created.id,
        UserUpdate(first_name="Olena"),
    )

    assert updated.first_name == "Olena"
    assert updated.last_name == user_data.last_name


def test_update_user_email(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    created = user_service.create(user_data)

    updated = user_service.update(
        created.id,
        UserUpdate(email="updated@example.com"),
    )

    assert updated.email == "updated@example.com"


def test_update_user_rejects_duplicate_email(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    user_service.create(user_data)
    second_user = user_service.create(
        UserCreate(
            email="other@example.com",
            first_name="Olena",
            last_name="Koval",
        )
    )

    with pytest.raises(UserAlreadyExistsError):
        user_service.update(
            second_user.id,
            UserUpdate(email=str(user_data.email)),
        )

    assert user_service.get_by_id(second_user.id).email == "other@example.com"


def test_update_user_raises_when_missing(
    user_service: UserService,
) -> None:
    with pytest.raises(UserNotFoundError):
        user_service.update(404, UserUpdate(first_name="Olena"))


def test_delete_user(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    created = user_service.create(user_data)

    user_service.delete(created.id)

    with pytest.raises(UserNotFoundError):
        user_service.get_by_id(created.id)


def test_delete_user_raises_when_missing(
    user_service: UserService,
) -> None:
    with pytest.raises(UserNotFoundError):
        user_service.delete(404)


def test_create_rolls_back_when_repository_fails(
    user_service: UserService,
    user_data: UserCreate,
) -> None:
    original_create = user_service.repository.create

    def create_then_fail(data: UserCreate) -> User:
        original_create(data)
        raise RuntimeError("unexpected persistence failure")

    user_service.repository.create = create_then_fail  # type: ignore[method-assign]

    with pytest.raises(RuntimeError, match="unexpected persistence failure"):
        user_service.create(user_data)

    assert user_service.repository.get_by_email(str(user_data.email)) is None
