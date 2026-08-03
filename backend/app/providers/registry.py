"""Provider registry — resolves the active provider(s) from configuration."""

from __future__ import annotations

import logging

from app.core.config import settings
from app.providers.base import ProviderError, WeatherProvider
from app.providers.mock import MockProvider

logger = logging.getLogger(__name__)


def list_providers() -> list[str]:
    """Names of providers that are usable given the current configuration."""
    names = ["mock"]
    if settings.openweather_api_key:
        names.append("openweather")
    return names


def get_provider(name: str | None = None) -> WeatherProvider:
    """Return a provider instance.

    Falls back to the deterministic mock provider when no real provider is
    configured, so the app is always runnable out of the box.
    """
    if name is None:
        name = "openweather" if settings.openweather_api_key else "mock"

    if name == "mock":
        return MockProvider()
    if name == "openweather":
        # Imported lazily so httpx client setup only happens when used.
        from app.providers.openweather import OpenWeatherProvider

        return OpenWeatherProvider()

    raise ProviderError(f"Unknown provider: {name}")
