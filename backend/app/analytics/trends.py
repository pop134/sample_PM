"""Historical trend & aggregation computations (WBS 1.3.1).

Aggregation is done in Python over fetched rows so it is portable across SQLite
and PostgreSQL. Granularities: hour, day, week, month.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime

Granularity = str  # one of: hour, day, week, month
VALID_GRANULARITIES = {"hour", "day", "week", "month"}


@dataclass
class TrendBucket:
    period: str
    start: datetime
    count: int
    avg: float | None
    min: float | None
    max: float | None


def bucket_key(dt: datetime, granularity: Granularity) -> tuple[str, datetime]:
    """Return a ``(label, bucket_start)`` pair for a timestamp."""
    if granularity == "hour":
        start = dt.replace(minute=0, second=0, microsecond=0)
        return start.strftime("%Y-%m-%d %H:00"), start
    if granularity == "day":
        start = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        return start.strftime("%Y-%m-%d"), start
    if granularity == "week":
        start = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        iso_year, iso_week, _ = start.isocalendar()
        # Normalise to the Monday of the ISO week.
        monday = start.fromordinal(start.toordinal() - start.weekday())
        return f"{iso_year}-W{iso_week:02d}", monday
    if granularity == "month":
        start = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return start.strftime("%Y-%m"), start
    raise ValueError(f"Unsupported granularity: {granularity}")


def aggregate(
    points: list[tuple[datetime, float | None]],
    granularity: Granularity,
) -> list[TrendBucket]:
    """Aggregate ``(timestamp, value)`` points into ordered time buckets."""
    if granularity not in VALID_GRANULARITIES:
        raise ValueError(f"Unsupported granularity: {granularity}")

    grouped: dict[str, list[float]] = defaultdict(list)
    starts: dict[str, datetime] = {}
    for ts, value in points:
        label, start = bucket_key(ts, granularity)
        starts[label] = start
        if value is not None:
            grouped[label].append(value)
        else:
            grouped.setdefault(label, [])

    buckets: list[TrendBucket] = []
    for label in sorted(starts, key=lambda k: starts[k]):
        values = grouped.get(label, [])
        buckets.append(
            TrendBucket(
                period=label,
                start=starts[label],
                count=len(values),
                avg=round(sum(values) / len(values), 2) if values else None,
                min=round(min(values), 2) if values else None,
                max=round(max(values), 2) if values else None,
            )
        )
    return buckets


def rolling_average(
    buckets: list[TrendBucket], window: int
) -> list[float | None]:
    """Simple moving average of bucket ``avg`` values over ``window`` buckets."""
    if window < 1:
        raise ValueError("window must be >= 1")
    out: list[float | None] = []
    values = [b.avg for b in buckets]
    for i in range(len(values)):
        window_vals = [v for v in values[max(0, i - window + 1) : i + 1] if v is not None]
        out.append(round(sum(window_vals) / len(window_vals), 2) if window_vals else None)
    return out
