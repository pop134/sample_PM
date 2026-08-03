"""Weather query service (WBS 1.2.2).

Encapsulates the read queries behind the REST API: current conditions,
historical ranges (filtered + paginated) and forecasts.
"""

from __future__ import annotations

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.forecast import Forecast
from app.models.location import Location
from app.models.observation import Observation


def get_location_or_404(db: Session, location_id: int) -> Location:
    location = db.get(Location, location_id)
    if location is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location {location_id} not found",
        )
    return location


def latest_observation(db: Session, location_id: int) -> Observation | None:
    return db.execute(
        select(Observation)
        .where(Observation.location_id == location_id)
        .order_by(Observation.observed_at.desc())
        .limit(1)
    ).scalar_one_or_none()


def _apply_time_filter(
    stmt: Select,
    column,
    start: datetime | None,
    end: datetime | None,
) -> Select:
    if start is not None:
        stmt = stmt.where(column >= start)
    if end is not None:
        stmt = stmt.where(column <= end)
    return stmt


def history(
    db: Session,
    location_id: int,
    *,
    start: datetime | None = None,
    end: datetime | None = None,
    page: int = 1,
    size: int = 100,
) -> tuple[list[Observation], int]:
    """Return a page of historical observations plus the total count."""
    base = select(Observation).where(Observation.location_id == location_id)
    base = _apply_time_filter(base, Observation.observed_at, start, end)

    total = db.scalar(
        _apply_time_filter(
            select(func.count()).select_from(Observation).where(
                Observation.location_id == location_id
            ),
            Observation.observed_at,
            start,
            end,
        )
    ) or 0

    rows = (
        db.execute(
            base.order_by(Observation.observed_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        .scalars()
        .all()
    )
    return list(rows), total


def forecasts(
    db: Session,
    location_id: int,
    *,
    start: datetime | None = None,
    end: datetime | None = None,
) -> list[Forecast]:
    """Return the most recently issued forecast rows for a location."""
    latest_issue = db.scalar(
        select(func.max(Forecast.issued_at)).where(
            Forecast.location_id == location_id
        )
    )
    if latest_issue is None:
        return []
    stmt = select(Forecast).where(
        Forecast.location_id == location_id,
        Forecast.issued_at == latest_issue,
    )
    stmt = _apply_time_filter(stmt, Forecast.target_time, start, end)
    return list(
        db.execute(stmt.order_by(Forecast.target_time.asc())).scalars().all()
    )
