from fastapi import FastAPI

from app.config import get_settings
from app.database import Base, engine

settings = get_settings()


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
        version="0.1.0",
    )

    if settings.app_env != "production":
        Base.metadata.create_all(bind=engine)

    return application


app = create_app()
