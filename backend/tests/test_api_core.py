"""Tests for WBS 1.2 — core API, auth and data services."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.db import SessionLocal
from app.core.security import hash_password
from app.models.user import User, UserRole


def _register_and_login(client: TestClient, email: str, password: str) -> str:
    client.post("/api/auth/register", json={"email": email, "password": password})
    resp = client.post(
        "/api/auth/token", data={"username": email, "password": password}
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


# --- 1.2.3 auth ------------------------------------------------------------
def test_register_login_me(client: TestClient) -> None:
    token = _register_and_login(client, "analyst@example.com", "s3cure-pass")
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "analyst@example.com"
    assert me.json()["role"] == "user"


def test_me_requires_auth(client: TestClient) -> None:
    assert client.get("/api/auth/me").status_code == 401


def test_duplicate_registration_conflicts(client: TestClient) -> None:
    client.post("/api/auth/register", json={"email": "dup@x.com", "password": "password1"})
    resp = client.post(
        "/api/auth/register", json={"email": "dup@x.com", "password": "password1"}
    )
    assert resp.status_code == 409


# --- 1.2.2 locations + authorization --------------------------------------
def test_create_location_requires_admin(client: TestClient) -> None:
    token = _register_and_login(client, "user2@example.com", "password1")
    resp = client.post(
        "/api/locations",
        json={"name": "Nowhere", "latitude": 10.0, "longitude": 20.0},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403


def test_admin_can_create_location(client: TestClient) -> None:
    with SessionLocal() as db:
        db.add(
            User(
                email="admin@example.com",
                hashed_password=hash_password("password1"),
                role=UserRole.ADMIN.value,
            )
        )
        db.commit()
    resp = client.post(
        "/api/auth/token",
        data={"username": "admin@example.com", "password": "password1"},
    )
    token = resp.json()["access_token"]
    created = client.post(
        "/api/locations",
        json={"name": "Reykjavik", "latitude": 64.1466, "longitude": -21.9426},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert created.status_code == 201, created.text
    assert created.json()["name"] == "Reykjavik"


def test_list_locations_paginated(client: TestClient) -> None:
    resp = client.get("/api/locations", params={"size": 2, "page": 1})
    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == {"items", "total", "page", "size", "pages"}
    assert len(body["items"]) <= 2
    assert body["total"] >= 5  # seeded defaults


# --- 1.2.2 weather queries -------------------------------------------------
def test_weather_current_and_history(client: TestClient) -> None:
    client.post("/api/ingestion/run")  # ensure data exists
    loc_id = client.get("/api/locations").json()["items"][0]["id"]

    current = client.get("/api/weather/current", params={"location_id": loc_id})
    assert current.status_code == 200
    assert current.json()["observation"] is not None

    hist = client.get(
        "/api/weather/history", params={"location_id": loc_id, "size": 10}
    )
    assert hist.status_code == 200
    assert hist.json()["total"] >= 1


def test_weather_forecast(client: TestClient) -> None:
    client.post("/api/ingestion/run")
    loc_id = client.get("/api/locations").json()["items"][0]["id"]
    resp = client.get("/api/weather/forecast", params={"location_id": loc_id})
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_unknown_location_404(client: TestClient) -> None:
    assert (
        client.get("/api/weather/current", params={"location_id": 999999}).status_code
        == 404
    )


# --- 1.2.4 OpenAPI ---------------------------------------------------------
def test_openapi_contract(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    paths = schema["paths"]
    for expected in [
        "/api/auth/token",
        "/api/weather/current",
        "/api/weather/history",
        "/api/locations",
    ]:
        assert expected in paths
