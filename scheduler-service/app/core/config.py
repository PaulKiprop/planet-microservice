from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "scheduler-service"
    app_version: str = "0.1.0"
    api_prefix: str = "/api/v1"
    serviceable_latitude_limit: float = 85.0
    accepted_window_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
