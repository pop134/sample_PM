"""Tests for WBS 1.6.1 — user preferences, saved locations, alert thresholds."""

from __future__ import annotations

from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, email: str) -> dict[str, str]:
    client.post("/api/auth/register", json={"email": email, "password": "password1"})
    token = client.post(
        "/api/auth/token", data={"username": email, "password": "password1"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_preferences_require_auth(client: TestClient) -> None:
    assert client.get("/api/preferences").status_code == 401


def test_get_and_update_preferences(client: TestClient) -> None:
    headers = _auth_headers(client, "pref1@example.com")
    got = client.get("/api/preferences", headers=headers)
    assert got.status_code == 200
    assert got.json()["temperature_unit"] == "c"

    updated = client.put(
        "/api/preferences",
        json={"temperature_unit": "f", "wind_unit": "mph"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["temperature_unit"] == "f"
    assert updated.json()["wind_unit"] == "mph"


def test_saved_locations_crud(client: TestClient) -> None:
    headers = _auth_headers(client, "pref2@example.com")
    loc_id = client.get("/api/locations").json()["items"][0]["id"]

    added = client.post(
        "/api/preferences/locations", json={"location_id": loc_id}, headers=headers
    )
    assert added.status_code == 201
    assert added.json()["location"]["id"] == loc_id

    listed = client.get("/api/preferences/locations", headers=headers)
    assert len(listed.json()) == 1

    # Idempotent add returns the existing saved location.
    again = client.post(
        "/api/preferences/locations", json={"location_id": loc_id}, headers=headers
    )
    assert again.status_code == 201
    assert len(client.get("/api/preferences/locations", headers=headers).json()) == 1

    removed = client.delete(
        f"/api/preferences/locations/{loc_id}", headers=headers
    )
    assert removed.status_code == 204
    assert client.get("/api/preferences/locations", headers=headers).json() == []


def test_alert_thresholds_crud(client: TestClient) -> None:
    headers = _auth_headers(client, "pref3@example.com")
    created = client.post(
        "/api/preferences/alerts",
        json={"metric": "temperature", "comparator": "gt", "value": 35.0},
        headers=headers,
    )
    assert created.status_code == 201
    threshold_id = created.json()["id"]

    listed = client.get("/api/preferences/alerts", headers=headers)
    assert len(listed.json()) == 1

    bad = client.post(
        "/api/preferences/alerts",
        json={"metric": "banana", "comparator": "gt", "value": 1.0},
        headers=headers,
    )
    assert bad.status_code == 400

    removed = client.delete(
        f"/api/preferences/alerts/{threshold_id}", headers=headers
    )
    assert removed.status_code == 204
    assert client.get("/api/preferences/alerts", headers=headers).json() == []


def test_preferences_are_user_scoped(client: TestClient) -> None:
    h1 = _auth_headers(client, "userA@example.com")
    h2 = _auth_headers(client, "userB@example.com")
    loc_id = client.get("/api/locations").json()["items"][0]["id"]
    client.post("/api/preferences/locations", json={"location_id": loc_id}, headers=h1)
    # User B sees none of user A's saved locations.
    assert client.get("/api/preferences/locations", headers=h2).json() == []
