"""Unit conversion and cleaning helpers used to build canonical readings.

Centralising the maths here (WBS 1.1.3) keeps every provider mapping consistent.
Canonical units: temperature °C, wind m/s, pressure hPa, humidity %, precip mm.
"""

from __future__ import annotations

from datetime import UTC, datetime

from app.schemas.weather import WeatherReading


def to_utc_naive(dt: datetime) -> datetime:
    """Return ``dt`` as a naive UTC datetime.

    Timestamps are stored naive-UTC so deduplication comparisons are exact
    regardless of the source timezone or the database backend's tz handling.
    """
    if dt.tzinfo is not None:
        dt = dt.astimezone(UTC).replace(tzinfo=None)
    return dt


def kelvin_to_celsius(k: float | None) -> float | None:
    return round(k - 273.15, 2) if k is not None else None


def fahrenheit_to_celsius(f: float | None) -> float | None:
    return round((f - 32) * 5 / 9, 2) if f is not None else None


def mph_to_ms(mph: float | None) -> float | None:
    return round(mph * 0.44704, 3) if mph is not None else None


def kmh_to_ms(kmh: float | None) -> float | None:
    return round(kmh / 3.6, 3) if kmh is not None else None


def clamp(value: float | None, low: float, high: float) -> float | None:
    """Clamp a value into ``[low, high]`` to reject obviously bad readings."""
    if value is None:
        return None
    return max(low, min(high, value))


def normalize_reading(reading: WeatherReading) -> WeatherReading:
    """Apply sanity clamps to a canonical reading before it is stored.

    Providers occasionally emit out-of-range values (e.g. -9999 sentinels);
    clamping keeps downstream analytics robust.
    """
    return reading.model_copy(
        update={
            "temperature_c": clamp(reading.temperature_c, -90, 60),
            "feels_like_c": clamp(reading.feels_like_c, -90, 60),
            "humidity_pct": clamp(reading.humidity_pct, 0, 100),
            "pressure_hpa": clamp(reading.pressure_hpa, 850, 1100),
            "wind_speed_ms": clamp(reading.wind_speed_ms, 0, 120),
            "wind_direction_deg": clamp(reading.wind_direction_deg, 0, 360),
            "precipitation_mm": clamp(reading.precipitation_mm, 0, 500),
            "cloud_cover_pct": clamp(reading.cloud_cover_pct, 0, 100),
        }
    )
