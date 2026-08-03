"""Observation model — a single canonical weather reading (time-series row)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class Observation(Base):
    """A normalised weather reading in canonical units.

    Canonical units: temperature °C, wind m/s, pressure hPa, humidity %,
    precipitation mm. Providers are normalised into these before storage.
    """

    __tablename__ = "observations"
    __table_args__ = (
        # Deduplicate identical readings from the same source.
        UniqueConstraint(
            "location_id", "observed_at", "source", name="uq_observation_dedup"
        ),
        # Primary access pattern: latest / ranged reads per location over time.
        Index("ix_observation_location_time", "location_id", "observed_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    location_id: Mapped[int] = mapped_column(
        ForeignKey("locations.id", ondelete="CASCADE"), index=True
    )
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    source: Mapped[str] = mapped_column(String(40))

    temperature_c: Mapped[float | None] = mapped_column(Float, default=None)
    feels_like_c: Mapped[float | None] = mapped_column(Float, default=None)
    humidity_pct: Mapped[float | None] = mapped_column(Float, default=None)
    pressure_hpa: Mapped[float | None] = mapped_column(Float, default=None)
    wind_speed_ms: Mapped[float | None] = mapped_column(Float, default=None)
    wind_direction_deg: Mapped[float | None] = mapped_column(Float, default=None)
    precipitation_mm: Mapped[float | None] = mapped_column(Float, default=None)
    cloud_cover_pct: Mapped[float | None] = mapped_column(Float, default=None)
    conditions: Mapped[str | None] = mapped_column(String(80), default=None)

    location: Mapped["Location"] = relationship(  # noqa: F821
        back_populates="observations"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"<Observation loc={self.location_id} at={self.observed_at} "
            f"t={self.temperature_c}°C src={self.source}>"
        )
