from typing import cast

from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.exceptions import UserAlreadyExistsError, UserNotFoundError


async def user_not_found_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    exc = cast(UserNotFoundError, exc)
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


async def user_already_exists_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    exc = cast(UserAlreadyExistsError, exc)
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )
