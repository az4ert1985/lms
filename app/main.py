from fastapi import FastAPI

from app.api.handlers import user_already_exists_handler, user_not_found_handler
from app.api.health import router as health_router
from app.api.routes.users import router as users_router
from app.config import get_settings
from app.exceptions import UserAlreadyExistsError, UserNotFoundError


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
    )

    application.add_exception_handler(
        UserNotFoundError,
        user_not_found_handler,
    )
    application.add_exception_handler(
        UserAlreadyExistsError,
        user_already_exists_handler,
    )

    application.include_router(
        health_router,
        prefix=settings.api_prefix,
    )

    application.include_router(
        users_router,
        prefix=settings.api_prefix,
    )

    return application


app = create_app()
