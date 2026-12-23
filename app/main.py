from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.routes.users import router as users_router
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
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
