"""Forecast vs. actual comparison logic (WBS 1.3.3).

Pairs forecast rows with the observation nearest their target time and computes
error metrics: MAE, RMSE and bias (mean signed error).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from math import sqrt


@dataclass
class AccuracyResult:
    metric: str
    sample_size: int
    mae: float | None
    rmse: float | None
    bias: float | None


def _nearest_actual(
    target: datetime,
    actuals: list[tuple[datetime, float]],
    tolerance: timedelta,
) -> float | None:
    best: float | None = None
    best_gap: timedelta | None = None
    for ts, value in actuals:
        gap = abs(ts - target)
        if gap <= tolerance and (best_gap is None or gap < best_gap):
            best_gap = gap
            best = value
    return best


def compare(
    metric: str,
    forecasts: list[tuple[datetime, float | None]],
    actuals: list[tuple[datetime, float | None]],
    *,
    tolerance: timedelta = timedelta(hours=1),
) -> AccuracyResult:
    """Compute accuracy metrics between forecast and actual series."""
    actual_pairs = [(ts, v) for ts, v in actuals if v is not None]
    errors: list[float] = []
    for target, predicted in forecasts:
        if predicted is None:
            continue
        actual = _nearest_actual(target, actual_pairs, tolerance)
        if actual is None:
            continue
        errors.append(predicted - actual)

    if not errors:
        return AccuracyResult(metric=metric, sample_size=0, mae=None, rmse=None, bias=None)

    n = len(errors)
    mae = sum(abs(e) for e in errors) / n
    rmse = sqrt(sum(e * e for e in errors) / n)
    bias = sum(errors) / n
    return AccuracyResult(
        metric=metric,
        sample_size=n,
        mae=round(mae, 3),
        rmse=round(rmse, 3),
        bias=round(bias, 3),
    )
