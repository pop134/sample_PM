"""Anomaly detection & threshold alerts (WBS 1.3.2).

Combines a statistical test (z-score against the series mean/std) with optional
absolute bounds, producing typed anomaly records the service layer persists as
``AlertEvent`` rows.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from statistics import mean, pstdev


@dataclass
class Anomaly:
    observed_at: datetime
    value: float
    kind: str  # high | low | spike
    z_score: float | None
    threshold: float | None
    severity: str
    message: str


# Sensible per-metric absolute bounds; anything outside is always an anomaly.
DEFAULT_BOUNDS: dict[str, tuple[float, float]] = {
    "temperature": (-40.0, 50.0),
    "humidity": (0.0, 100.0),
    "pressure": (870.0, 1085.0),
    "wind_speed": (0.0, 40.0),
    "precipitation": (0.0, 100.0),
}


def _severity(z: float | None, out_of_bounds: bool) -> str:
    if out_of_bounds or (z is not None and abs(z) >= 4):
        return "critical"
    if z is not None and abs(z) >= 3:
        return "warning"
    return "info"


def detect(
    metric: str,
    points: list[tuple[datetime, float | None]],
    *,
    z_threshold: float = 3.0,
    bounds: tuple[float, float] | None = None,
) -> list[Anomaly]:
    """Detect anomalies in a metric's ``(timestamp, value)`` series."""
    values = [(ts, v) for ts, v in points if v is not None]
    if not values:
        return []

    lo, hi = bounds if bounds is not None else DEFAULT_BOUNDS.get(
        metric, (float("-inf"), float("inf"))
    )

    nums = [v for _, v in values]
    mu = mean(nums)
    sigma = pstdev(nums) if len(nums) > 1 else 0.0

    anomalies: list[Anomaly] = []
    for ts, value in values:
        z = (value - mu) / sigma if sigma > 0 else None
        out_of_bounds = value < lo or value > hi
        statistical = z is not None and abs(z) >= z_threshold

        if not (out_of_bounds or statistical):
            continue

        if value > hi or (z is not None and z >= z_threshold):
            kind = "high"
        elif value < lo or (z is not None and z <= -z_threshold):
            kind = "low"
        else:  # pragma: no cover - defensive
            kind = "spike"

        threshold = hi if kind == "high" else lo if kind == "low" else None
        anomalies.append(
            Anomaly(
                observed_at=ts,
                value=round(value, 2),
                kind=kind,
                z_score=round(z, 2) if z is not None else None,
                threshold=threshold if threshold not in (float("inf"), float("-inf")) else None,
                severity=_severity(z, out_of_bounds),
                message=(
                    f"{metric} {kind} anomaly: {round(value, 2)} "
                    f"(mean {round(mu, 2)}"
                    + (f", z={round(z, 2)}" if z is not None else "")
                    + ")"
                ),
            )
        )
    return anomalies
