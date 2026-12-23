from unittest.mock import Mock

import pytest
from app.exceptions import UserAlreadyExistsError, UserNotFoundError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.user import UserService
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


@pytest.fixture
def mocked_session() -> Mock:
    return Mock(spec=Session)


@pytest.fixture
def mocked_repository() -> Mock:
    return Mock(spec=UserRepository)


@pytest.fixture
def isolated_user_service(
    mocked_session: Mock,
    mocked_repository: Mock,
) -> UserService:
    return UserService(
        session=mocked_session,
        repository=mocked_repository,
    )


@pytest.fixture
def user() -> User:
    return User(
        id=7,
        email="student@example.com",
        first_name="Ivan",
        last_name="Petrenko",
        is_active=True,
    )


@pytest.fixture
def user_data() -> UserCreate:
    return UserCreate(
        email="student@example.com",
        first_name="Ivan",
        last_name="Petrenko",
    )


def make_integrity_error() -> IntegrityError:
    return IntegrityError("INSERT INTO users", {}, Exception("unique constraint"))


def test_create_user_delegates_to_repository_and_commits(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user_data: UserCreate,
    user: User,
) -> None:
    mocked_repository.get_by_email.return_value = None
    mocked_repository.create.return_value = user

    result = isolated_user_service.create(user_data)

    assert result is user
    mocked_repository.get_by_email.assert_called_once_with(str(user_data.email))
    mocked_repository.create.assert_called_once_with(user_data)
    mocked_session.commit.assert_called_once_with()
    mocked_session.rollback.assert_not_called()


def test_create_user_rejects_existing_email_and_rolls_back(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user_data: UserCreate,
    user: User,
) -> None:
    mocked_repository.get_by_email.return_value = user

    with pytest.raises(UserAlreadyExistsError) as error:
        isolated_user_service.create(user_data)

    assert error.value.email == str(user_data.email)
    mocked_repository.create.assert_not_called()
    mocked_session.commit.assert_not_called()
    mocked_session.rollback.assert_called_once_with()


def test_create_translates_integrity_error_and_rolls_back(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user_data: UserCreate,
    user: User,
) -> None:
    mocked_repository.get_by_email.return_value = None
    mocked_repository.create.return_value = user
    mocked_session.commit.side_effect = make_integrity_error()

    with pytest.raises(UserAlreadyExistsError) as error:
        isolated_user_service.create(user_data)

    assert error.value.email == str(user_data.email)
    mocked_session.rollback.assert_called_once_with()


def test_get_by_id_returns_user(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    user: User,
) -> None:
    mocked_repository.get_by_id.return_value = user

    assert isolated_user_service.get_by_id(user.id) is user
    mocked_repository.get_by_id.assert_called_once_with(user.id)


def test_get_by_id_raises_for_missing_user(
    isolated_user_service: UserService,
    mocked_repository: Mock,
) -> None:
    mocked_repository.get_by_id.return_value = None

    with pytest.raises(UserNotFoundError) as error:
        isolated_user_service.get_by_id(404)

    assert error.value.identifier == 404


def test_get_by_email_returns_user(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    user: User,
) -> None:
    mocked_repository.get_by_email.return_value = user

    assert isolated_user_service.get_by_email(user.email) is user
    mocked_repository.get_by_email.assert_called_once_with(user.email)


def test_get_by_email_raises_for_missing_user(
    isolated_user_service: UserService,
    mocked_repository: Mock,
) -> None:
    mocked_repository.get_by_email.return_value = None

    with pytest.raises(UserNotFoundError) as error:
        isolated_user_service.get_by_email("missing@example.com")

    assert error.value.identifier == "missing@example.com"


def test_get_all_forwards_pagination(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    user: User,
) -> None:
    mocked_repository.get_all.return_value = [user]

    result = isolated_user_service.get_all(offset=5, limit=20)

    assert result == [user]
    mocked_repository.get_all.assert_called_once_with(offset=5, limit=20)


@pytest.mark.parametrize(
    ("offset", "limit"),
    [(-1, 10), (0, 0), (0, 101)],
)
def test_get_all_rejects_invalid_pagination_without_repository_call(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    offset: int,
    limit: int,
) -> None:
    with pytest.raises(ValueError):
        isolated_user_service.get_all(offset=offset, limit=limit)

    mocked_repository.get_all.assert_not_called()


def test_update_user_delegates_and_commits(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user: User,
) -> None:
    data = UserUpdate(first_name="Olena")
    mocked_repository.get_by_id.return_value = user
    mocked_repository.update.return_value = user

    result = isolated_user_service.update(user.id, data)

    assert result is user
    mocked_repository.update.assert_called_once_with(user, data)
    mocked_session.commit.assert_called_once_with()
    mocked_session.rollback.assert_not_called()


def test_update_user_rejects_missing_user_and_rolls_back(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
) -> None:
    mocked_repository.get_by_id.return_value = None

    with pytest.raises(UserNotFoundError) as error:
        isolated_user_service.update(404, UserUpdate(first_name="Olena"))

    assert error.value.identifier == 404
    mocked_repository.update.assert_not_called()
    mocked_session.rollback.assert_called_once_with()
    mocked_session.commit.assert_not_called()


def test_update_user_rejects_email_used_by_another_user(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user: User,
) -> None:
    another_user = User(
        id=8,
        email="taken@example.com",
        first_name="Olena",
        last_name="Koval",
        is_active=True,
    )
    mocked_repository.get_by_id.return_value = user
    mocked_repository.get_by_email.return_value = another_user

    with pytest.raises(UserAlreadyExistsError) as error:
        isolated_user_service.update(
            user.id,
            UserUpdate(email="taken@example.com"),
        )

    assert error.value.email == "taken@example.com"
    mocked_repository.update.assert_not_called()
    mocked_session.rollback.assert_called_once_with()


def test_update_allows_current_users_own_email(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    user: User,
) -> None:
    mocked_repository.get_by_id.return_value = user
    mocked_repository.get_by_email.return_value = user
    mocked_repository.update.return_value = user
    data = UserUpdate(email=user.email)

    result = isolated_user_service.update(user.id, data)

    assert result is user
    mocked_repository.update.assert_called_once_with(user, data)


def test_update_translates_integrity_error_when_email_is_present(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user: User,
) -> None:
    data = UserUpdate(email="new@example.com")
    mocked_repository.get_by_id.return_value = user
    mocked_repository.get_by_email.return_value = None
    mocked_repository.update.return_value = user
    mocked_session.commit.side_effect = make_integrity_error()

    with pytest.raises(UserAlreadyExistsError) as error:
        isolated_user_service.update(user.id, data)

    assert error.value.email == "new@example.com"
    mocked_session.rollback.assert_called_once_with()


def test_update_reraises_integrity_error_without_email(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user: User,
) -> None:
    mocked_repository.get_by_id.return_value = user
    mocked_repository.update.return_value = user
    mocked_session.commit.side_effect = make_integrity_error()

    with pytest.raises(IntegrityError):
        isolated_user_service.update(
            user.id,
            UserUpdate(first_name="Olena"),
        )

    mocked_session.rollback.assert_called_once_with()


def test_delete_user_delegates_and_commits(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user: User,
) -> None:
    mocked_repository.get_by_id.return_value = user

    isolated_user_service.delete(user.id)

    mocked_repository.delete.assert_called_once_with(user)
    mocked_session.commit.assert_called_once_with()
    mocked_session.rollback.assert_not_called()


def test_delete_missing_user_rolls_back(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
) -> None:
    mocked_repository.get_by_id.return_value = None

    with pytest.raises(UserNotFoundError):
        isolated_user_service.delete(404)

    mocked_repository.delete.assert_not_called()
    mocked_session.rollback.assert_called_once_with()
    mocked_session.commit.assert_not_called()


def test_write_operation_rolls_back_unexpected_repository_error(
    isolated_user_service: UserService,
    mocked_repository: Mock,
    mocked_session: Mock,
    user_data: UserCreate,
) -> None:
    mocked_repository.get_by_email.return_value = None
    mocked_repository.create.side_effect = RuntimeError("repository failure")

    with pytest.raises(RuntimeError, match="repository failure"):
        isolated_user_service.create(user_data)

    mocked_session.rollback.assert_called_once_with()
    mocked_session.commit.assert_not_called()
