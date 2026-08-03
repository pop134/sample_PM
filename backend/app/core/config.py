"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings.

    Values are read from environment variables (or a local ``.env`` file).
    See ``.env.example`` for the full list.
    """

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- General -----------------------------------------------------------
    app_name: str = "Weather Tracking & Analysis Dashboard"
    environment: str = Field(default="development")
    debug: bool = True

    # --- Database ----------------------------------------------------------
    database_url: str = Field(default="sqlite:///./weather.db")

    # --- CORS --------------------------------------------------------------
    cors_origins: list[str] = Field(default=["http://localhost:5173"])

    # --- Security (used from WBS 1.2.3 onward) -----------------------------
    secret_key: str = Field(default="change-me-in-production")
    access_token_expire_minutes: int = 60 * 24

    # --- Ingestion (used from WBS 1.1 onward) ------------------------------
    ingestion_enabled: bool = True
    ingestion_interval_seconds: int = 900
    openweather_api_key: str | None = None
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5"

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    """Return a cached ``Settings`` instance."""
    return Settings()


settings = get_settings()
