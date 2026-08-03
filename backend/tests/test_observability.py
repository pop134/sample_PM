"""Tests for WBS 1.7.4 — metrics endpoint and request instrumentation."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_metrics_endpoint_exposes_counters(client: TestClient) -> None:
    # Generate some traffic so counters are populated.
    client.get("/api/health")
    client.get("/api/locations")

    resp = client.get("/api/metrics")
    assert resp.status_code == 200
    assert "text/plain" in resp.headers["content-type"]
    body = resp.text
    assert "http_requests_total" in body


def test_metrics_counts_error_responses(client: TestClient) -> None:
    client.get("/api/weather/current", params={"location_id": 999999})  # 404
    body = client.get("/api/metrics").text
    assert 'status="404"' in body
