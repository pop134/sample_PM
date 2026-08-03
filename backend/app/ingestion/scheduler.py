"""APScheduler-based ingestion scheduler (WBS 1.1.2).

Runs an ingestion cycle on a fixed interval. Wired into the FastAPI lifespan so
polling starts with the app and stops cleanly on shutdown.
"""

from __future__ import annotations

import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import settings
from app.ingestion.poller import poll_all_locations

logger = logging.getLogger(__name__)

_scheduler: AsyncIOScheduler | None = None
INGESTION_JOB_ID = "weather-ingestion"


async def _run_cycle() -> None:
    try:
        await poll_all_locations()
    except Exception:  # noqa: BLE001 - never let a cycle kill the scheduler
        logger.exception("Ingestion cycle raised")


def start_scheduler() -> AsyncIOScheduler | None:
    """Start the interval-based ingestion scheduler, if enabled."""
    global _scheduler
    if not settings.ingestion_enabled:
        logger.info("Ingestion disabled (INGESTION_ENABLED=false)")
        return None
    if _scheduler is not None:
        return _scheduler

    _scheduler = AsyncIOScheduler()
    _scheduler.add_job(
        _run_cycle,
        trigger=IntervalTrigger(seconds=settings.ingestion_interval_seconds),
        id=INGESTION_JOB_ID,
        next_run_time=None,  # first run scheduled after one interval
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    _scheduler.start()
    logger.info(
        "Ingestion scheduler started (interval=%ss)",
        settings.ingestion_interval_seconds,
    )
    return _scheduler


def shutdown_scheduler() -> None:
    """Stop the scheduler if it is running."""
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        logger.info("Ingestion scheduler stopped")
