import os
from functools import lru_cache
from pathlib import Path
from typing import Literal, cast

from dotenv import dotenv_values
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["development", "test", "production"]

ALLOWED_ENVIRONMENTS = ("development", "test", "production")


def get_environment() -> Environment:
    environment = os.getenv("APP_ENV", "development")

    if environment not in ALLOWED_ENVIRONMENTS:
        raise ValueError(f"Unsupported environment: {environment}")

    return cast(Environment, environment)


def get_env_file() -> Path:
    environment = get_environment()
    return Path(f".env.{environment}")


class Settings(BaseSettings):
    app_env: Environment = "development"
    app_name: str = "LMS API development environment"
    app_version: str = "0.1.0"
    debug: bool = True
    api_prefix: str = "/api/v1/development"
    database_url: str | None = None

    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("api_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        value = value.rstrip("/")
        if not value.startswith("/"):
            value = f"/{value}"
        return value


@lru_cache
def get_settings() -> Settings:
    environment = get_environment()
    env_file = get_env_file()

    file_settings = dotenv_values(env_file) if env_file.is_file() else {}

    settings_data = {
        **file_settings,
        **os.environ,
        "app_env": environment,
    }

    return Settings.model_validate(settings_data)
