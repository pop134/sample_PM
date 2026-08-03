"""Contract test for the OpenWeather provider using a mocked HTTP transport (WBS 1.7.1)."""

from __future__ import annotations

import httpx
import pytest
import respx

from app.core.cache import provider_cache
from app.providers.openweather import OpenWeatherProvider
from app.schemas.weather import GeoPoint

POINT = GeoPoint(name="London", latitude=51.5074, longitude=-0.1278)

CURRENT_PAYLOAD = {
    "dt": 1_754_200_000,
    "main": {"temp": 288.15, "feels_like": 287.0, "humidity": 72, "pressure": 1012},
    "wind": {"speed": 4.1, "deg": 210},
    "clouds": {"all": 40},
    "weather": [{"description": "scattered clouds"}],
    "rain": {"1h": 0.5},
}


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    provider_cache.clear()


@respx.mock
async def test_fetch_current_maps_payload() -> None:
    route = respx.get("https://api.openweathermap.org/data/2.5/weather").mock(
        return_value=httpx.Response(200, json=CURRENT_PAYLOAD)
    )
    provider = OpenWeatherProvider(api_key="test-key")
    reading = await provider.fetch_current(POINT)
    await provider.aclose()

    assert route.called
    assert reading.source == "openweather"
    assert reading.temperature_c == 15.0  # 288.15K -> 15.0C
    assert reading.humidity_pct == 72
    assert reading.wind_speed_ms == 4.1
    assert reading.conditions == "Scattered Clouds"


@respx.mock
async def test_response_is_cached() -> None:
    route = respx.get("https://api.openweathermap.org/data/2.5/weather").mock(
        return_value=httpx.Response(200, json=CURRENT_PAYLOAD)
    )
    provider = OpenWeatherProvider(api_key="test-key")
    await provider.fetch_current(POINT)
    await provider.fetch_current(POINT)  # served from cache
    await provider.aclose()

    assert route.call_count == 1  # second call hit the TTL cache


@respx.mock
async def test_retry_then_success() -> None:
    route = respx.get("https://api.openweathermap.org/data/2.5/weather").mock(
        side_effect=[
            httpx.Response(503),
            httpx.Response(200, json=CURRENT_PAYLOAD),
        ]
    )
    provider = OpenWeatherProvider(api_key="test-key")
    reading = await provider.fetch_current(POINT)
    await provider.aclose()

    assert route.call_count == 2  # first failed, retried, then succeeded
    assert reading.temperature_c == 15.0
