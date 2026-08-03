"""Tests for WBS 1.3 — analytics engine (trends, anomalies, forecast accuracy)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.analytics.anomalies import detect
from app.analytics.forecast_accuracy import compare
from app.analytics.trends import aggregate, rolling_average
from app.core.db import SessionLocal
from app.models.location import Location
from app.models.observation import Observation

BASE = datetime(2026, 8, 1, tzinfo=UTC)


# --- 1.3.1 trends / aggregation -------------------------------------------
def test_aggregate_by_day() -> None:
    points = [
        (BASE, 10.0),
        (BASE + timedelta(hours=6), 20.0),
        (BASE + timedelta(days=1), 30.0),
    ]
    buckets = aggregate(points, "day")
    assert len(buckets) == 2
    assert buckets[0].avg == 15.0
    assert buckets[0].min == 10.0 and buckets[0].max == 20.0
    assert buckets[1].count == 1


def test_rolling_average() -> None:
    points = [(BASE + timedelta(days=i), float(i)) for i in range(4)]
    buckets = aggregate(points, "day")
    roll = rolling_average(buckets, window=2)
    assert roll[0] == 0.0
    assert roll[1] == 0.5  # (0+1)/2
    assert roll[3] == 2.5  # (2+3)/2


# --- 1.3.2 anomaly detection ----------------------------------------------
def test_detect_flags_out_of_bounds() -> None:
    points = [(BASE + timedelta(hours=i), 20.0) for i in range(10)]
    points.append((BASE + timedelta(hours=11), 80.0))  # above temperature bound (50)
    anomalies = detect("temperature", points)
    assert any(a.kind == "high" and a.value == 80.0 for a in anomalies)


def test_detect_statistical_spike() -> None:
    points = [(BASE + timedelta(hours=i), 10.0) for i in range(20)]
    points.append((BASE + timedelta(hours=21), 25.0))  # z-score spike within bounds
    anomalies = detect("temperature", points, z_threshold=3.0)
    assert any(a.value == 25.0 for a in anomalies)


# --- 1.3.3 forecast accuracy ----------------------------------------------
def test_forecast_accuracy_metrics() -> None:
    forecasts = [(BASE, 10.0), (BASE + timedelta(hours=1), 20.0)]
    actuals = [(BASE, 12.0), (BASE + timedelta(hours=1), 18.0)]
    result = compare("temperature", forecasts, actuals)
    assert result.sample_size == 2
    assert result.mae == 2.0
    assert result.bias == 0.0  # +(-2) and +2 cancel


# --- 1.3 API ---------------------------------------------------------------
def _seed_series(location_name: str, lat: float, lon: float) -> int:
    with SessionLocal() as db:
        loc = Location(name=location_name, latitude=lat, longitude=lon)
        db.add(loc)
        db.commit()
        rows = [
            Observation(
                location_id=loc.id,
                observed_at=(BASE + timedelta(hours=i)).replace(tzinfo=None),
                source="mock",
                temperature_c=15.0 + (i % 5),
            )
            for i in range(48)
        ]
        rows.append(
            Observation(
                location_id=loc.id,
                observed_at=(BASE + timedelta(hours=49)).replace(tzinfo=None),
                source="mock",
                temperature_c=95.0,  # clear anomaly
            )
        )
        db.add_all(rows)
        db.commit()
        return loc.id


def test_trends_endpoint(client: TestClient) -> None:
    loc_id = _seed_series("Trend City", 12.34, 56.78)
    resp = client.get(
        "/api/analytics/trends",
        params={"location_id": loc_id, "metric": "temperature", "granularity": "day"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["metric"] == "temperature"
    assert len(body["points"]) >= 2
    assert body["points"][0]["rolling_avg"] is not None


def test_anomaly_scan_and_alerts(client: TestClient) -> None:
    loc_id = _seed_series("Anomaly City", -12.34, -56.78)
    scan = client.post(
        "/api/analytics/anomalies/scan",
        params={"location_id": loc_id, "metric": "temperature"},
    )
    assert scan.status_code == 200
    assert scan.json()["new_alerts"] >= 1

    # Re-scanning is idempotent — no duplicate alerts.
    rescan = client.post(
        "/api/analytics/anomalies/scan",
        params={"location_id": loc_id, "metric": "temperature"},
    )
    assert rescan.json()["new_alerts"] == 0

    alerts = client.get("/api/analytics/alerts", params={"location_id": loc_id})
    assert alerts.status_code == 200
    assert alerts.json()["total"] >= 1


def test_forecast_accuracy_endpoint(client: TestClient) -> None:
    client.post("/api/ingestion/run")
    loc_id = client.get("/api/locations").json()["items"][0]["id"]
    resp = client.get(
        "/api/analytics/forecast-accuracy",
        params={"location_id": loc_id, "metric": "temperature"},
    )
    assert resp.status_code == 200
    assert "mae" in resp.json()


def test_invalid_metric_returns_400(client: TestClient) -> None:
    loc_id = client.get("/api/locations").json()["items"][0]["id"]
    resp = client.get(
        "/api/analytics/trends",
        params={"location_id": loc_id, "metric": "banana"},
    )
    assert resp.status_code == 400
