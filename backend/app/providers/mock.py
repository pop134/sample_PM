"""Deterministic synthetic provider.

Lets the whole stack run and ingest realistic-looking data with no API key or
network access — used as the default provider in development and in tests.
Values are a smooth function of location and time, so they are reproducible.
"""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from app.providers.base import WeatherProvider
from app.schemas.weather import GeoPoint, WeatherReading

_CONDITIONS = ["Clear", "Partly cloudy", "Cloudy", "Light rain", "Rain", "Fog"]


def _seed(point: GeoPoint, when: datetime) -> float:
    """A smooth pseudo-random-but-deterministic driver in ``[0, 1)``."""
    day_fraction = (when.hour * 60 + when.minute) / 1440
    base = math.sin(math.radians(point.latitude) + day_fraction * 2 * math.pi)
    return (base + 1) / 2


class MockProvider(WeatherProvider):
    name = "mock"

    async def fetch_current(self, point: GeoPoint) -> WeatherReading:
        now = datetime.now(UTC).replace(second=0, microsecond=0)
        return self._reading(point, now)

    async def fetch_forecast(
        self, point: GeoPoint, hours: int = 24
    ) -> list[WeatherReading]:
        start = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
        return [self._reading(point, start + timedelta(hours=h)) for h in range(hours)]

    def _reading(self, point: GeoPoint, when: datetime) -> WeatherReading:
        s = _seed(point, when)
        # Diurnal temperature swing around a latitude-driven baseline.
        baseline = 20 - abs(point.latitude) * 0.3
        diurnal = 6 * math.sin((when.hour / 24) * 2 * math.pi - math.pi / 2)
        temp = round(baseline + diurnal + (s - 0.5) * 4, 2)
        return WeatherReading(
            observed_at=when,
            source=self.name,
            temperature_c=temp,
            feels_like_c=round(temp - s * 2, 2),
            humidity_pct=round(40 + s * 55, 1),
            pressure_hpa=round(1005 + (s - 0.5) * 30, 1),
            wind_speed_ms=round(s * 12, 2),
            wind_direction_deg=round((point.longitude + when.hour * 15) % 360, 1),
            precipitation_mm=round(max(0.0, (s - 0.7)) * 10, 2),
            cloud_cover_pct=round(s * 100, 1),
            conditions=_CONDITIONS[int(s * len(_CONDITIONS)) % len(_CONDITIONS)],
        )
