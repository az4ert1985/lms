from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import UserAlreadyExistsError, UserNotFoundError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    """Implements user business rules and owns write transactions."""

    def __init__(
        self,
        session: Session,
        repository: UserRepository | None = None,
    ) -> None:
        self.session = session
        self.repository = repository or UserRepository(session)

    @contextmanager
    def _transaction(self) -> Iterator[None]:
        """Commit a successful write operation and roll back any failure."""
        try:
            yield
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def create(self, data: UserCreate) -> User:
        try:
            with self._transaction():
                if self.repository.get_by_email(str(data.email)) is not None:
                    raise UserAlreadyExistsError(str(data.email))

                return self.repository.create(data)
        except IntegrityError as exc:
            # Covers the race where another transaction inserts the email
            # after the existence check but before this transaction commits.
            raise UserAlreadyExistsError(str(data.email)) from exc

    def get_by_id(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def get_by_email(self, email: str) -> User:
        user = self.repository.get_by_email(email)
        if user is None:
            raise UserNotFoundError(email)
        return user

    def get_all(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[User]:
        if offset < 0:
            raise ValueError("offset must be greater than or equal to zero")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        return self.repository.get_all(offset=offset, limit=limit)

    def update(self, user_id: int, data: UserUpdate) -> User:
        try:
            with self._transaction():
                user = self.repository.get_by_id(user_id)
                if user is None:
                    raise UserNotFoundError(user_id)

                values = data.model_dump(exclude_unset=True, exclude_none=True)
                email = values.get("email")
                if email is not None:
                    existing = self.repository.get_by_email(str(email))
                    if existing is not None and existing.id != user_id:
                        raise UserAlreadyExistsError(str(email))

                return self.repository.update(user, data)
        except IntegrityError as exc:
            email = data.email
            if email is not None:
                raise UserAlreadyExistsError(str(email)) from exc
            raise

    def delete(self, user_id: int) -> None:
        with self._transaction():
            user = self.repository.get_by_id(user_id)
            if user is None:
                raise UserNotFoundError(user_id)
            self.repository.delete(user)
