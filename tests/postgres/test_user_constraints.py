import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

pytestmark = pytest.mark.postgres


def test_postgres_enforces_unique_user_email(postgres_session: Session) -> None:
    insert_user = text(
        """
        INSERT INTO users (email, first_name, last_name, is_active)
        VALUES (:email, :first_name, :last_name, TRUE)
        """
    )
    values = {
        "email": "unique@example.com",
        "first_name": "Unique",
        "last_name": "User",
    }

    postgres_session.execute(insert_user, values)
    with pytest.raises(IntegrityError):
        postgres_session.execute(insert_user, values)
    postgres_session.rollback()


def test_postgres_enforces_not_null_user_columns(
    postgres_session: Session,
) -> None:
    with pytest.raises(IntegrityError):
        postgres_session.execute(
            text(
                """
                INSERT INTO users (email, last_name, is_active)
                VALUES ('not-null@example.com', 'User', TRUE)
                """
            )
        )
    postgres_session.rollback()
