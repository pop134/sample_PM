"""Ingestion control & observability endpoints (WBS 1.1)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.db import get_db
from app.ingestion.poller import poll_all_locations
from app.models.location import Location
from app.models.observation import Observation
from app.providers import list_providers

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


class IngestionStatus(BaseModel):
    enabled: bool
    interval_seconds: int
    providers: list[str]
    tracked_locations: int
    total_observations: int
    latest_observation_at: str | None


class IngestionRunResult(BaseModel):
    stored: int


@router.get("/status", response_model=IngestionStatus)
def ingestion_status(db: Session = Depends(get_db)) -> IngestionStatus:
    locations = db.scalar(select(func.count()).select_from(Location)) or 0
    observations = db.scalar(select(func.count()).select_from(Observation)) or 0
    latest = db.scalar(select(func.max(Observation.observed_at)))
    return IngestionStatus(
        enabled=settings.ingestion_enabled,
        interval_seconds=settings.ingestion_interval_seconds,
        providers=list_providers(),
        tracked_locations=locations,
        total_observations=observations,
        latest_observation_at=latest.isoformat() if latest else None,
    )


@router.post("/run", response_model=IngestionRunResult, summary="Trigger a cycle now")
async def run_ingestion() -> IngestionRunResult:
    """Run one ingestion cycle immediately (useful for demos and tests)."""
    stored = await poll_all_locations()
    return IngestionRunResult(stored=stored)
