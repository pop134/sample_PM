"""AlertEvent model — anomalies flagged by the analytics engine (WBS 1.3.2)."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class AlertKind(StrEnum):
    HIGH = "high"
    LOW = "low"
    SPIKE = "spike"


class AlertSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertEvent(Base):
    __tablename__ = "alert_events"
    __table_args__ = (
        # An anomaly is identified by its location, metric, kind and timestamp.
        UniqueConstraint(
            "location_id", "metric", "kind", "observed_at", name="uq_alert_dedup"
        ),
        Index("ix_alert_location_time", "location_id", "observed_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    location_id: Mapped[int] = mapped_column(
        ForeignKey("locations.id", ondelete="CASCADE"), index=True
    )
    metric: Mapped[str] = mapped_column(String(40))
    kind: Mapped[str] = mapped_column(String(20))
    severity: Mapped[str] = mapped_column(String(20), default=AlertSeverity.WARNING.value)
    value: Mapped[float] = mapped_column(Float)
    threshold: Mapped[float | None] = mapped_column(Float, default=None)
    z_score: Mapped[float | None] = mapped_column(Float, default=None)
    message: Mapped[str] = mapped_column(String(255))
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    location: Mapped["Location"] = relationship()  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover
        return f"<AlertEvent {self.kind} {self.metric}={self.value} loc={self.location_id}>"
