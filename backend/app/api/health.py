"""Health and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import __version__
from app.core.db import get_db
from app.core.metrics import metrics

router = APIRouter(tags=["health"])


@router.get("/health", summary="Liveness probe")
def health() -> dict[str, str]:
    """Return a simple liveness signal."""
    return {"status": "ok", "version": __version__}


@router.get("/health/ready", summary="Readiness probe")
def ready(db: Session = Depends(get_db)) -> dict[str, str]:
    """Return readiness, verifying database connectivity."""
    db.execute(text("SELECT 1"))
    return {"status": "ready"}


@router.get(
    "/metrics",
    summary="Prometheus metrics",
    response_class=Response,
    responses={200: {"content": {"text/plain": {}}}},
)
def prometheus_metrics() -> Response:
    """Expose in-process counters in Prometheus text exposition format (WBS 1.7.4)."""
    return Response(content=metrics.render(), media_type="text/plain; version=0.0.4")
