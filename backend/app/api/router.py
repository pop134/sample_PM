"""Aggregate API router.

Each requirement PR registers its sub-router here so ``main`` stays stable.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.api import (
    analytics,
    auth,
    health,
    ingestion,
    locations,
    preferences,
    weather,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(locations.router)
api_router.include_router(weather.router)
api_router.include_router(analytics.router)
api_router.include_router(preferences.router)
api_router.include_router(ingestion.router)
