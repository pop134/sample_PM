"""Weather query endpoints — current, history, forecast (WBS 1.2.2)."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.common import Page
from app.schemas.weather import CurrentConditions, ForecastOut, ObservationOut
from app.services import weather_service

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get(
    "/current",
    response_model=CurrentConditions,
    summary="Latest observed conditions for a location",
)
def current(
    location_id: int = Query(..., description="Target location id"),
    db: Session = Depends(get_db),
) -> CurrentConditions:
    location = weather_service.get_location_or_404(db, location_id)
    obs = weather_service.latest_observation(db, location_id)
    return CurrentConditions(
        location_id=location.id,
        location_name=location.name,
        observation=ObservationOut.model_validate(obs) if obs else None,
    )


@router.get(
    "/history",
    response_model=Page[ObservationOut],
    summary="Historical observations over a time range",
)
def history(
    location_id: int = Query(..., description="Target location id"),
    start: datetime | None = Query(default=None, description="ISO start (inclusive)"),
    end: datetime | None = Query(default=None, description="ISO end (inclusive)"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
) -> Page[ObservationOut]:
    weather_service.get_location_or_404(db, location_id)
    rows, total = weather_service.history(
        db, location_id, start=start, end=end, page=page, size=size
    )
    return Page.create(
        [ObservationOut.model_validate(r) for r in rows], total, page, size
    )


@router.get(
    "/forecast",
    response_model=list[ForecastOut],
    summary="Most recent forecast for a location",
)
def forecast(
    location_id: int = Query(..., description="Target location id"),
    start: datetime | None = Query(default=None),
    end: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[ForecastOut]:
    weather_service.get_location_or_404(db, location_id)
    rows = weather_service.forecasts(db, location_id, start=start, end=end)
    return [ForecastOut.model_validate(r) for r in rows]
