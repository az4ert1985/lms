from fastapi import FastAPI

from app.api.routes import courses, departments, faculties, health
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        version="0.2.0",
    )

    application.include_router(courses.router, prefix="/api/v1")
    application.include_router(health.router, prefix="/api/v1")
    application.include_router(faculties.router, prefix="/api/v1")
    application.include_router(departments.router, prefix="/api/v1")

    return application


app = create_app()
