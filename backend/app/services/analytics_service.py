"""Analytics service — bridges DB rows and the analytics computations (WBS 1.3)."""

from __future__ import annotations

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics import METRIC_COLUMNS
from app.analytics.anomalies import detect
from app.analytics.forecast_accuracy import AccuracyResult, compare
from app.analytics.trends import TrendBucket, aggregate, rolling_average
from app.models.alert_event import AlertEvent
from app.models.forecast import Forecast
from app.models.observation import Observation


def _metric_column(metric: str) -> str:
    if metric not in METRIC_COLUMNS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown metric '{metric}'. Valid: {sorted(METRIC_COLUMNS)}",
        )
    return METRIC_COLUMNS[metric]


def _observation_points(
    db: Session,
    location_id: int,
    metric: str,
    start: datetime | None,
    end: datetime | None,
) -> list[tuple[datetime, float | None]]:
    col = _metric_column(metric)
    stmt = select(Observation).where(Observation.location_id == location_id)
    if start is not None:
        stmt = stmt.where(Observation.observed_at >= start)
    if end is not None:
        stmt = stmt.where(Observation.observed_at <= end)
    rows = db.execute(stmt.order_by(Observation.observed_at.asc())).scalars().all()
    return [(r.observed_at, getattr(r, col)) for r in rows]


def get_trends(
    db: Session,
    location_id: int,
    metric: str,
    granularity: str,
    *,
    start: datetime | None = None,
    end: datetime | None = None,
    window: int = 3,
) -> tuple[list[TrendBucket], list[float | None]]:
    points = _observation_points(db, location_id, metric, start, end)
    buckets = aggregate(points, granularity)
    return buckets, rolling_average(buckets, window)


def scan_anomalies(
    db: Session,
    location_id: int,
    metric: str,
    *,
    z_threshold: float = 3.0,
    start: datetime | None = None,
    end: datetime | None = None,
) -> list[AlertEvent]:
    """Detect anomalies and persist any new ones as AlertEvents (idempotent)."""
    points = _observation_points(db, location_id, metric, start, end)
    found = detect(metric, points, z_threshold=z_threshold)

    existing = {
        (a.kind, a.observed_at)
        for a in db.execute(
            select(AlertEvent).where(
                AlertEvent.location_id == location_id, AlertEvent.metric == metric
            )
        ).scalars()
    }

    created: list[AlertEvent] = []
    for anomaly in found:
        if (anomaly.kind, anomaly.observed_at) in existing:
            continue
        event = AlertEvent(
            location_id=location_id,
            metric=metric,
            kind=anomaly.kind,
            severity=anomaly.severity,
            value=anomaly.value,
            threshold=anomaly.threshold,
            z_score=anomaly.z_score,
            message=anomaly.message,
            observed_at=anomaly.observed_at,
        )
        db.add(event)
        created.append(event)
    if created:
        db.commit()
        for event in created:
            db.refresh(event)
    return created


def list_alerts(
    db: Session,
    location_id: int | None = None,
    *,
    page: int = 1,
    size: int = 50,
) -> tuple[list[AlertEvent], int]:
    from sqlalchemy import func

    stmt = select(AlertEvent)
    count_stmt = select(func.count()).select_from(AlertEvent)
    if location_id is not None:
        stmt = stmt.where(AlertEvent.location_id == location_id)
        count_stmt = count_stmt.where(AlertEvent.location_id == location_id)
    total = db.scalar(count_stmt) or 0
    rows = (
        db.execute(
            stmt.order_by(AlertEvent.observed_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        .scalars()
        .all()
    )
    return list(rows), total


def forecast_accuracy(
    db: Session, location_id: int, metric: str
) -> AccuracyResult:
    col = _metric_column(metric)
    latest_issue = db.scalar(
        select(Forecast.issued_at)
        .where(Forecast.location_id == location_id)
        .order_by(Forecast.issued_at.desc())
        .limit(1)
    )
    forecasts: list[tuple[datetime, float | None]] = []
    if latest_issue is not None:
        fc_rows = (
            db.execute(
                select(Forecast).where(
                    Forecast.location_id == location_id,
                    Forecast.issued_at == latest_issue,
                )
            )
            .scalars()
            .all()
        )
        forecasts = [(r.target_time, getattr(r, col)) for r in fc_rows]

    actuals = _observation_points(db, location_id, metric, None, None)
    return compare(metric, forecasts, actuals)
