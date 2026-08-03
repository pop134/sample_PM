"""Persist canonical readings to the time-series store with dedup (WBS 1.1.3)."""

from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ingestion.normalize import to_utc_naive
from app.models.observation import Observation
from app.schemas.weather import WeatherReading

logger = logging.getLogger(__name__)


def store_readings(
    db: Session, location_id: int, readings: list[WeatherReading]
) -> int:
    """Insert ``readings`` for a location, skipping duplicates.

    Duplicates are detected on ``(location_id, observed_at, source)`` — the same
    unique key enforced at the database level. Timestamps are normalised to
    naive UTC so the comparison is exact. Returns the number of new rows.
    """
    if not readings:
        return 0

    # Pre-load existing keys in the affected time window to avoid per-row queries.
    timestamps = {to_utc_naive(r.observed_at) for r in readings}
    existing = db.execute(
        select(Observation.observed_at, Observation.source).where(
            Observation.location_id == location_id,
            Observation.observed_at.in_(timestamps),
        )
    ).all()
    existing_keys = {(ts, src) for ts, src in existing}

    inserted = 0
    seen: set[tuple] = set()
    for reading in readings:
        observed_at = to_utc_naive(reading.observed_at)
        key = (observed_at, reading.source)
        if key in existing_keys or key in seen:
            continue
        seen.add(key)
        db.add(
            Observation(
                location_id=location_id,
                observed_at=observed_at,
                source=reading.source,
                temperature_c=reading.temperature_c,
                feels_like_c=reading.feels_like_c,
                humidity_pct=reading.humidity_pct,
                pressure_hpa=reading.pressure_hpa,
                wind_speed_ms=reading.wind_speed_ms,
                wind_direction_deg=reading.wind_direction_deg,
                precipitation_mm=reading.precipitation_mm,
                cloud_cover_pct=reading.cloud_cover_pct,
                conditions=reading.conditions,
            )
        )
        inserted += 1

    db.commit()
    if inserted:
        logger.info("Stored %d new observation(s) for location %d", inserted, location_id)
    return inserted
