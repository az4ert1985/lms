import pytest
from app.schemas.user import UserCreate, UserUpdate
from pydantic import ValidationError


def test_user_create_valid() -> None:
    user = UserCreate(
        email="student@example.com",
        first_name="Ivan",
        last_name="Petrenko",
    )

    assert user.email == "student@example.com"
    assert user.first_name == "Ivan"
    assert user.last_name == "Petrenko"


def test_user_create_invalid_email() -> None:
    with pytest.raises(ValidationError):
        UserCreate(
            email="invalid-email",
            first_name="Ivan",
            last_name="Petrenko",
        )


def test_user_create_empty_first_name() -> None:
    with pytest.raises(ValidationError):
        UserCreate(
            email="student@example.com",
            first_name="",
            last_name="Petrenko",
        )


def test_user_update_partial() -> None:
    data = UserUpdate(first_name="Olena")

    assert data.model_dump(exclude_unset=True) == {
        "first_name": "Olena",
    }


def test_user_update_empty() -> None:
    data = UserUpdate()

    assert data.model_dump(exclude_unset=True) == {}
