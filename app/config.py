from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LMS API"
    app_env: str = "development"
    debug: bool = False

    host: str = "0.0.0.0"  # nosec B104 -- required for Docker container networking
    port: int = 8000

    database_url: str = "sqlite:///./lms.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
