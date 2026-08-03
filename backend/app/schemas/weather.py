"""Canonical weather schemas shared across ingestion, storage and the API."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class GeoPoint(BaseModel):
    """A geographic coordinate a provider can be queried with."""

    name: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    country: str | None = None
    timezone: str | None = None


class WeatherReading(BaseModel):
    """A single normalised weather reading in canonical units.

    Units: temperature °C, wind m/s, pressure hPa, humidity %, precipitation mm.
    Every provider maps its raw payload into this shape via ``ingestion.normalize``.
    """

    model_config = ConfigDict(from_attributes=True)

    observed_at: datetime
    source: str
    temperature_c: float | None = None
    feels_like_c: float | None = None
    humidity_pct: float | None = None
    pressure_hpa: float | None = None
    wind_speed_ms: float | None = None
    wind_direction_deg: float | None = None
    precipitation_mm: float | None = None
    cloud_cover_pct: float | None = None
    conditions: str | None = None

    def dedup_key(self, location_id: int) -> tuple[int, datetime, str]:
        """Stable identity used to deduplicate readings on write."""
        return (location_id, self.observed_at, self.source)


class ObservationOut(BaseModel):
    """A stored observation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: int
    observed_at: datetime
    source: str
    temperature_c: float | None = None
    feels_like_c: float | None = None
    humidity_pct: float | None = None
    pressure_hpa: float | None = None
    wind_speed_ms: float | None = None
    wind_direction_deg: float | None = None
    precipitation_mm: float | None = None
    cloud_cover_pct: float | None = None
    conditions: str | None = None


class ForecastOut(BaseModel):
    """A stored forecast returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: int
    issued_at: datetime
    target_time: datetime
    source: str
    temperature_c: float | None = None
    humidity_pct: float | None = None
    pressure_hpa: float | None = None
    wind_speed_ms: float | None = None
    precipitation_mm: float | None = None
    conditions: str | None = None


class CurrentConditions(BaseModel):
    """Latest observation for a location, with location context."""

    location_id: int
    location_name: str
    observation: ObservationOut | None
