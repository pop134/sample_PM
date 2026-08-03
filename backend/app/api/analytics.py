"""Analytics endpoints — trends, anomalies/alerts, forecast accuracy (WBS 1.3)."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.analytics import (
    AlertEventOut,
    AnomalyScanResult,
    ForecastAccuracyOut,
    TrendPoint,
    TrendResponse,
)
from app.schemas.common import Page
from app.services import analytics_service, weather_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get(
    "/trends",
    response_model=TrendResponse,
    summary="Aggregated trend series for a metric (WBS 1.3.1)",
)
def trends(
    location_id: int = Query(...),
    metric: str = Query(
        "temperature",
        description="temperature|humidity|pressure|wind_speed|precipitation",
    ),
    granularity: str = Query("day", description="hour|day|week|month"),
    start: datetime | None = Query(default=None),
    end: datetime | None = Query(default=None),
    window: int = Query(default=3, ge=1, le=30, description="Rolling-average window"),
    db: Session = Depends(get_db),
) -> TrendResponse:
    weather_service.get_location_or_404(db, location_id)
    buckets, rolling = analytics_service.get_trends(
        db, location_id, metric, granularity, start=start, end=end, window=window
    )
    points = [
        TrendPoint(
            period=b.period,
            start=b.start,
            count=b.count,
            avg=b.avg,
            min=b.min,
            max=b.max,
            rolling_avg=roll,
        )
        for b, roll in zip(buckets, rolling, strict=True)
    ]
    return TrendResponse(
        location_id=location_id,
        metric=metric,
        granularity=granularity,
        points=points,
    )


@router.post(
    "/anomalies/scan",
    response_model=AnomalyScanResult,
    summary="Detect anomalies and record alert events (WBS 1.3.2)",
)
def scan_anomalies(
    location_id: int = Query(...),
    metric: str = Query("temperature"),
    z_threshold: float = Query(default=3.0, ge=1.0, le=6.0),
    db: Session = Depends(get_db),
) -> AnomalyScanResult:
    weather_service.get_location_or_404(db, location_id)
    created = analytics_service.scan_anomalies(
        db, location_id, metric, z_threshold=z_threshold
    )
    return AnomalyScanResult(
        location_id=location_id,
        metric=metric,
        new_alerts=len(created),
        alerts=[AlertEventOut.model_validate(a) for a in created],
    )


@router.get(
    "/alerts",
    response_model=Page[AlertEventOut],
    summary="List recorded alert events (WBS 1.3.2)",
)
def list_alerts(
    location_id: int | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> Page[AlertEventOut]:
    rows, total = analytics_service.list_alerts(
        db, location_id, page=page, size=size
    )
    return Page.create(
        [AlertEventOut.model_validate(r) for r in rows], total, page, size
    )


@router.get(
    "/forecast-accuracy",
    response_model=ForecastAccuracyOut,
    summary="Forecast vs. actual accuracy metrics (WBS 1.3.3)",
)
def forecast_accuracy(
    location_id: int = Query(...),
    metric: str = Query("temperature"),
    db: Session = Depends(get_db),
) -> ForecastAccuracyOut:
    weather_service.get_location_or_404(db, location_id)
    result = analytics_service.forecast_accuracy(db, location_id, metric)
    return ForecastAccuracyOut(
        location_id=location_id,
        metric=result.metric,
        sample_size=result.sample_size,
        mae=result.mae,
        rmse=result.rmse,
        bias=result.bias,
    )
