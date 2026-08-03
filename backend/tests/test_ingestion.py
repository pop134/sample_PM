"""Tests for WBS 1.1 — providers, normalization, storage and ingestion API."""

from __future__ import annotations

import asyncio

import pytest
from fastapi.testclient import TestClient

from app.core.cache import TTLCache
from app.core.db import SessionLocal
from app.core.rate_limit import TokenBucket
from app.core.retry import RetryError, retry_async
from app.ingestion.normalize import kelvin_to_celsius, mph_to_ms, normalize_reading
from app.ingestion.store import store_readings
from app.models.location import Location
from app.providers.mock import MockProvider
from app.schemas.weather import GeoPoint, WeatherReading

POINT = GeoPoint(name="Testville", latitude=40.0, longitude=-3.0)


# --- 1.1.1 providers -------------------------------------------------------
async def test_mock_provider_is_deterministic() -> None:
    provider = MockProvider()
    a = await provider.fetch_current(POINT)
    b = await provider.fetch_current(POINT)
    assert a.temperature_c == b.temperature_c
    assert a.source == "mock"


async def test_mock_forecast_length() -> None:
    provider = MockProvider()
    forecast = await provider.fetch_forecast(POINT, hours=12)
    assert len(forecast) == 12
    assert all(isinstance(r, WeatherReading) for r in forecast)


# --- 1.1.3 normalization ---------------------------------------------------
def test_unit_conversions() -> None:
    assert kelvin_to_celsius(273.15) == 0.0
    assert mph_to_ms(10) == pytest.approx(4.4704, rel=1e-3)


def test_normalize_clamps_out_of_range() -> None:
    reading = WeatherReading(
        observed_at="2026-08-03T00:00:00Z",
        source="mock",
        humidity_pct=250,
        temperature_c=-9999,
    )
    cleaned = normalize_reading(reading)
    assert cleaned.humidity_pct == 100
    assert cleaned.temperature_c == -90


# --- 1.1.3 storage + dedup -------------------------------------------------
def test_store_deduplicates() -> None:
    with SessionLocal() as db:
        loc = Location(name="Dedup City", latitude=1.23, longitude=4.56)
        db.add(loc)
        db.commit()
        reading = WeatherReading(
            observed_at="2026-08-03T10:00:00Z", source="mock", temperature_c=15
        )
        first = store_readings(db, loc.id, [reading])
        second = store_readings(db, loc.id, [reading])
        assert first == 1
        assert second == 0


# --- 1.1.4 resilience ------------------------------------------------------
def test_ttl_cache_expiry() -> None:
    cache = TTLCache(default_ttl=0.05)
    cache.set("k", "v")
    assert cache.get("k") == "v"
    import time

    time.sleep(0.06)
    assert cache.get("k") is None


async def test_token_bucket_throttles() -> None:
    bucket = TokenBucket(rate=100, capacity=1)
    loop = asyncio.get_event_loop()
    start = loop.time()
    await bucket.acquire()  # consumes the single starting token immediately
    await bucket.acquire()  # must wait ~1/100s for a refill
    assert loop.time() - start >= 0.005


async def test_retry_gives_up() -> None:
    async def always_fail() -> None:
        raise ValueError("nope")

    with pytest.raises(RetryError):
        await retry_async(always_fail, attempts=2, base_delay=0.001)


# --- 1.1 API ---------------------------------------------------------------
def test_ingestion_run_and_status(client: TestClient) -> None:
    run = client.post("/api/ingestion/run")
    assert run.status_code == 200
    assert run.json()["stored"] >= 0

    status = client.get("/api/ingestion/status")
    assert status.status_code == 200
    body = status.json()
    assert body["tracked_locations"] >= 5  # seeded defaults
    assert "mock" in body["providers"]
