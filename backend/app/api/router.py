"""Aggregate API router.

Each requirement PR registers its sub-router here so ``main`` stays stable.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.api import health

api_router = APIRouter()
api_router.include_router(health.router)
