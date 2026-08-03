"""FastAPI application entrypoint."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.middleware import RequestObservabilityMiddleware
from app.api.router import api_router
from app.core.config import settings
from app.core.db import SessionLocal, init_db
from app.core.logging import configure_logging
from app.ingestion.scheduler import shutdown_scheduler, start_scheduler
from app.ingestion.seed import seed_locations


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialise resources on startup and tear them down on shutdown."""
    configure_logging()
    init_db()
    with SessionLocal() as db:
        seed_locations(db)
    start_scheduler()
    try:
        yield
    finally:
        shutdown_scheduler()


TAGS_METADATA = [
    {"name": "auth", "description": "Registration, login and the current user."},
    {"name": "locations", "description": "Tracked geographic locations."},
    {"name": "weather", "description": "Current conditions, history and forecasts."},
    {"name": "analytics", "description": "Trends, anomaly alerts and forecast accuracy."},
    {"name": "preferences", "description": "Saved locations, units and alert thresholds."},
    {"name": "ingestion", "description": "Ingestion status and manual triggers."},
    {"name": "health", "description": "Liveness and readiness probes."},
]


def create_app() -> FastAPI:
    """Application factory."""
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        summary="Ingests, stores, analyses and serves weather time-series data.",
        description=(
            "REST API for the Weather Tracking & Analysis Dashboard.\n\n"
            "- **Auth**: OAuth2 password flow issuing JWT bearer tokens.\n"
            "- **Weather**: current conditions, paginated history and forecasts.\n"
            "- **Ingestion**: scheduled polling of external providers.\n\n"
            "Interactive docs at `/docs`; the raw contract at `/openapi.json`."
        ),
        contact={"name": "Weather Dashboard Team", "url": "https://github.com/pop134/sample_PM"},
        license_info={"name": "MIT"},
        openapi_tags=TAGS_METADATA,
        lifespan=lifespan,
    )

    app.add_middleware(RequestObservabilityMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api")

    @app.get("/", tags=["meta"], summary="Service metadata")
    def root() -> dict[str, str]:
        return {"service": settings.app_name, "version": __version__, "docs": "/docs"}

    return app


app = create_app()
