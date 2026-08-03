"""Provider abstraction — the contract every weather source implements."""

from __future__ import annotations

import abc

from app.schemas.weather import GeoPoint, WeatherReading


class ProviderError(Exception):
    """Raised when a provider cannot return usable data."""


class WeatherProvider(abc.ABC):
    """Base class for external weather data providers.

    Concrete providers implement the raw fetch calls; normalisation into the
    canonical :class:`WeatherReading` is handled by ``ingestion.normalize`` so
    the mapping logic lives in one place per provider.
    """

    #: Short, stable identifier stored on each observation's ``source`` column.
    name: str = "base"

    @abc.abstractmethod
    async def fetch_current(self, point: GeoPoint) -> WeatherReading:
        """Return the current conditions for ``point``."""

    @abc.abstractmethod
    async def fetch_forecast(
        self, point: GeoPoint, hours: int = 24
    ) -> list[WeatherReading]:
        """Return hourly forecast readings for ``point``."""

    async def aclose(self) -> None:
        """Release any resources (HTTP clients). Override if needed."""
        return None
