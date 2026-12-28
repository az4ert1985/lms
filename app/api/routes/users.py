from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.api.dependencies import get_user_service
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services.user import UserService

router = APIRouter(prefix="/users", tags=["Users"])

UserServiceDependency = Annotated[UserService, Depends(get_user_service)]


@router.post(
    "",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    data: UserCreate,
    user_service: UserServiceDependency,
) -> UserRead:
    return UserRead.model_validate(user_service.create(data))


@router.get("", response_model=list[UserRead])
def get_users(
    user_service: UserServiceDependency,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[UserRead]:
    users = user_service.get_all(offset=offset, limit=limit)
    return [UserRead.model_validate(user) for user in users]


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: Annotated[int, Path(gt=0)],
    user_service: UserServiceDependency,
) -> UserRead:
    return UserRead.model_validate(user_service.get_by_id(user_id))


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: Annotated[int, Path(gt=0)],
    data: UserUpdate,
    user_service: UserServiceDependency,
) -> UserRead:
    return UserRead.model_validate(user_service.update(user_id, data))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: Annotated[int, Path(gt=0)],
    user_service: UserServiceDependency,
) -> Response:
    user_service.delete(user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
