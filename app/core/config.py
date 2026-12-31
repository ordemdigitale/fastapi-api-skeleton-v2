"""
Centralized application configuration.

All environment-driven settings live here so the rest of the codebase never
reads `os.environ` directly. This keeps configuration testable and makes it
obvious where to look when a setting needs to change.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- General -----------------------------------------------------------
    PROJECT_NAME: str = "Product Service"
    ENVIRONMENT: str = "local"  # local | staging | production
    DEBUG: bool = True

    # --- API -----------------------------------------------------------------
    API_V1_PREFIX: str = "/api/v1"

    # --- Database ------------------------------------------------------------
    # Defaults to a local SQLite file so the boilerplate runs out of the box.
    # Swap for a Postgres/MySQL DSN in production via the .env file, e.g.:
    # DATABASE_URL=postgresql+psycopg://user:password@host:5432/dbname
    DATABASE_URL: str = "sqlite:///./app.db"
    DATABASE_ECHO: bool = False

    # --- CORS ------------------------------------------------------------------
    CORS_ORIGINS: list[str] = ["*"]

    # --- Pagination defaults ---------------------------------------------------
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings accessor.

    Using lru_cache means the .env file / environment is only parsed once per
    process, and `get_settings()` can be safely used as a FastAPI dependency.
    """
    return Settings()


settings = get_settings()
