"""Shared pytest fixtures."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

# Use a dedicated, disposable SQLite database for the test session.
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_weather.db")
os.environ.setdefault("INGESTION_ENABLED", "false")  # no background scheduler in tests

import pytest
from fastapi.testclient import TestClient

from app.core.db import Base, engine, init_db
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def _prepare_database() -> Iterator[None]:
    """Start each test session from a clean schema."""
    db_file = Path("./test_weather.db")
    if db_file.exists():
        db_file.unlink()
    init_db()
    yield
    Base.metadata.drop_all(bind=engine)
    if db_file.exists():
        db_file.unlink()


@pytest.fixture()
def client() -> Iterator[TestClient]:
    with TestClient(app) as c:
        yield c
