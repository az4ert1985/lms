import os
from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["dev", "test", "prod"]


def get_environment_file() -> str:
    environment = os.getenv("APP_ENV", "dev")

    if environment not in {"dev", "test", "prod"}:
        raise ValueError(f"Unsupported environment: {environment}")
    return f".env.{environment}"


class Settings(BaseSettings):
    app_name: str = "LMS API"
    app_env: str = "dev"
    debug: bool = False

    database_url: str = "postgresql+psycopg://lms:lms_password@localhost:5432/lms"

    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    model_config = SettingsConfigDict(
        env_file=get_environment_file(),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
