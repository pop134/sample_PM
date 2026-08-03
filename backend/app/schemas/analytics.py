"""Analytics response schemas (WBS 1.3)."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TrendPoint(BaseModel):
    period: str
    start: datetime
    count: int
    avg: float | None
    min: float | None
    max: float | None
    rolling_avg: float | None = None


class TrendResponse(BaseModel):
    location_id: int
    metric: str
    granularity: str
    points: list[TrendPoint]


class AlertEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: int
    metric: str
    kind: str
    severity: str
    value: float
    threshold: float | None
    z_score: float | None
    message: str
    observed_at: datetime
    created_at: datetime


class AnomalyScanResult(BaseModel):
    location_id: int
    metric: str
    new_alerts: int
    alerts: list[AlertEventOut]


class ForecastAccuracyOut(BaseModel):
    location_id: int
    metric: str
    sample_size: int
    mae: float | None
    rmse: float | None
    bias: float | None
