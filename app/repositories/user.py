from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, data: UserCreate) -> User:
        user = User(**data.model_dump())

        self.session.add(user)
        self.session.flush()
        self.session.refresh(user)

        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)

        return self.session.scalar(statement)

    def get_all(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[User]:
        statement = select(User).order_by(User.id).offset(offset).limit(limit)

        return list(self.session.scalars(statement).all())

    def update(
        self,
        user: User,
        data: UserUpdate,
    ) -> User:
        values = data.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )

        for field, value in values.items():
            setattr(user, field, value)

        self.session.flush()
        self.session.refresh(user)

        return user

    def delete(self, user: User) -> None:
        self.session.delete(user)
        self.session.flush()
