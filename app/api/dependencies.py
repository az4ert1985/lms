from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.user import UserService


def get_user_service(
    session: Annotated[Session, Depends(get_db)],
) -> UserService:
    return UserService(session)
