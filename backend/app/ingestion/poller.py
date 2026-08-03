"""Poll a provider for one or more locations and persist the results (WBS 1.1.2)."""

from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.ingestion.normalize import normalize_reading
from app.ingestion.store import store_forecasts, store_readings
from app.models.location import Location
from app.providers import get_provider
from app.providers.base import ProviderError
from app.schemas.weather import GeoPoint

logger = logging.getLogger(__name__)


async def poll_location(
    db: Session, location: Location, provider_name: str | None = None
) -> int:
    """Fetch current + short forecast for one location and store new readings."""
    provider = get_provider(provider_name)
    point = GeoPoint(
        name=location.name,
        latitude=location.latitude,
        longitude=location.longitude,
        country=location.country,
        timezone=location.timezone,
    )
    try:
        current = await provider.fetch_current(point)
        forecast = await provider.fetch_forecast(point, hours=24)
    except ProviderError as exc:
        logger.error("Polling failed for %s: %s", location.name, exc)
        return 0
    finally:
        await provider.aclose()

    # Current conditions are actuals (observations); the forecast list feeds the
    # separate forecasts table used for forecast-vs-actual analytics.
    stored = store_readings(db, location.id, [normalize_reading(current)])
    store_forecasts(db, location.id, [normalize_reading(r) for r in forecast])
    return stored


async def poll_all_locations(provider_name: str | None = None) -> int:
    """Poll every tracked location. Used by the scheduled ingestion job."""
    total = 0
    with SessionLocal() as db:
        locations = db.execute(select(Location)).scalars().all()
        for location in locations:
            total += await poll_location(db, location, provider_name)
    logger.info("Ingestion cycle complete: %d new observations", total)
    return total
