"""Forecast model — predicted conditions, kept distinct from actuals (WBS 1.2.1).

Storing forecasts separately from observations lets the analytics engine compare
forecast-vs-actual (WBS 1.3.3) and keeps the two time-series cleanly indexed.
"""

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


class Forecast(Base):
    __tablename__ = "forecasts"
    __table_args__ = (
        UniqueConstraint(
            "location_id",
            "target_time",
            "source",
            name="uq_forecast_dedup",
        ),
        Index("ix_forecast_location_target", "location_id", "target_time"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    location_id: Mapped[int] = mapped_column(
        ForeignKey("locations.id", ondelete="CASCADE"), index=True
    )
    # When the forecast was produced vs. the time it predicts for.
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    target_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    source: Mapped[str] = mapped_column(String(40))

    temperature_c: Mapped[float | None] = mapped_column(Float, default=None)
    humidity_pct: Mapped[float | None] = mapped_column(Float, default=None)
    pressure_hpa: Mapped[float | None] = mapped_column(Float, default=None)
    wind_speed_ms: Mapped[float | None] = mapped_column(Float, default=None)
    precipitation_mm: Mapped[float | None] = mapped_column(Float, default=None)
    conditions: Mapped[str | None] = mapped_column(String(80), default=None)

    location: Mapped["Location"] = relationship()  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Forecast loc={self.location_id} target={self.target_time}>"
