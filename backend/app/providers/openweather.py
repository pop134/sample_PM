"""OpenWeatherMap provider client (WBS 1.1.1).

Wraps the current-weather and forecast endpoints, mapping raw JSON into the
canonical :class:`WeatherReading`. Resilience (retries, rate limiting, caching)
from WBS 1.1.4 is applied around every outbound call.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime

import httpx

from app.core.cache import provider_cache
from app.core.config import settings
from app.core.rate_limit import TokenBucket
from app.core.retry import retry_async
from app.ingestion.normalize import kelvin_to_celsius
from app.providers.base import ProviderError, WeatherProvider
from app.schemas.weather import GeoPoint, WeatherReading

logger = logging.getLogger(__name__)


class OpenWeatherProvider(WeatherProvider):
    name = "openweather"

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        *,
        requests_per_second: float = 1.0,
        cache_ttl: float = 300.0,
    ) -> None:
        self.api_key = api_key or settings.openweather_api_key
        if not self.api_key:
            raise ProviderError("OPENWEATHER_API_KEY is not configured")
        self.base_url = (base_url or settings.openweather_base_url).rstrip("/")
        self._client = httpx.AsyncClient(timeout=10.0)
        self._bucket = TokenBucket(rate=requests_per_second)
        self._cache_ttl = cache_ttl

    async def aclose(self) -> None:
        await self._client.aclose()

    async def _get(self, path: str, params: dict[str, object]) -> dict:
        cache_key = f"{self.name}:{path}:{sorted(params.items())}"
        cached = provider_cache.get(cache_key)
        if cached is not None:
            return cached

        await self._bucket.acquire()

        async def _call() -> dict:
            resp = await self._client.get(
                f"{self.base_url}{path}",
                params={**params, "appid": self.api_key},
            )
            resp.raise_for_status()
            return resp.json()

        try:
            data = await retry_async(
                _call, attempts=3, exceptions=(httpx.HTTPError,)
            )
        except Exception as exc:  # noqa: BLE001
            raise ProviderError(f"openweather request failed: {exc}") from exc

        provider_cache.set(cache_key, data, ttl=self._cache_ttl)
        return data

    async def fetch_current(self, point: GeoPoint) -> WeatherReading:
        data = await self._get(
            "/weather", {"lat": point.latitude, "lon": point.longitude}
        )
        return self._map_current(data)

    async def fetch_forecast(
        self, point: GeoPoint, hours: int = 24
    ) -> list[WeatherReading]:
        # OWM free forecast is 3-hourly; request enough slots to cover `hours`.
        count = max(1, min(40, hours // 3 or 1))
        data = await self._get(
            "/forecast",
            {"lat": point.latitude, "lon": point.longitude, "cnt": count},
        )
        return [self._map_current(item) for item in data.get("list", [])]

    @staticmethod
    def _map_current(data: dict) -> WeatherReading:
        main = data.get("main", {})
        wind = data.get("wind", {})
        clouds = data.get("clouds", {})
        weather = (data.get("weather") or [{}])[0]
        rain = data.get("rain", {})
        dt = data.get("dt")
        observed_at = (
            datetime.fromtimestamp(dt, tz=UTC) if dt else datetime.now(UTC)
        )
        return WeatherReading(
            observed_at=observed_at,
            source="openweather",
            temperature_c=kelvin_to_celsius(main.get("temp")),
            feels_like_c=kelvin_to_celsius(main.get("feels_like")),
            humidity_pct=main.get("humidity"),
            pressure_hpa=main.get("pressure"),
            wind_speed_ms=wind.get("speed"),
            wind_direction_deg=wind.get("deg"),
            precipitation_mm=rain.get("1h") or rain.get("3h"),
            cloud_cover_pct=clouds.get("all"),
            conditions=weather.get("description", "").title() or None,
        )
