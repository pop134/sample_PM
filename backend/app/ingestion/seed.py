"""Seed a handful of default locations so ingestion has something to poll."""

from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.location import Location

logger = logging.getLogger(__name__)

DEFAULT_LOCATIONS = [
    {"name": "London", "country": "GB", "latitude": 51.5074,
     "longitude": -0.1278, "timezone": "Europe/London"},
    {"name": "New York", "country": "US", "latitude": 40.7128,
     "longitude": -74.0060, "timezone": "America/New_York"},
    {"name": "Tokyo", "country": "JP", "latitude": 35.6762,
     "longitude": 139.6503, "timezone": "Asia/Tokyo"},
    {"name": "Sydney", "country": "AU", "latitude": -33.8688,
     "longitude": 151.2093, "timezone": "Australia/Sydney"},
    {"name": "São Paulo", "country": "BR", "latitude": -23.5505,
     "longitude": -46.6333, "timezone": "America/Sao_Paulo"},
]


def seed_locations(db: Session) -> int:
    """Insert default locations if they are not already present. Idempotent."""
    created = 0
    for spec in DEFAULT_LOCATIONS:
        exists = db.execute(
            select(Location).where(
                Location.latitude == spec["latitude"],
                Location.longitude == spec["longitude"],
            )
        ).scalar_one_or_none()
        if exists is None:
            db.add(Location(**spec))
            created += 1
    if created:
        db.commit()
        logger.info("Seeded %d default location(s)", created)
    return created
