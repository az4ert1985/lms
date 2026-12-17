import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["development", "test", "production"]


def get_env_file() -> Path:
    environment = os.getenv("APP_ENV", "development")

    allowed_environments = {
        "development",
        "test",
        "production",
    }

    if environment not in allowed_environments:
        raise ValueError(f"Unsupported environment: {environment}")

    return Path(f".env.{environment}")


class Settings(BaseSettings):
    app_env: Environment = "development"
    app_name: str = "LMS API development environment"
    app_version: str = "0.1.0"
    debug: bool = True
    api_prefix: str = "/api/v1/development/"

    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
        env_file=get_env_file(),
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
