"""Preferences service — CRUD for units, saved locations and thresholds (WBS 1.6.1)."""

from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics import METRIC_COLUMNS
from app.models.preferences import (
    AlertThreshold,
    SavedLocation,
    UserPreference,
)
from app.schemas.preferences import (
    AlertThresholdCreate,
    PreferenceUpdate,
)
from app.services.weather_service import get_location_or_404


def get_or_create_preference(db: Session, user_id: int) -> UserPreference:
    pref = db.execute(
        select(UserPreference).where(UserPreference.user_id == user_id)
    ).scalar_one_or_none()
    if pref is None:
        pref = UserPreference(user_id=user_id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return pref


def update_preference(
    db: Session, user_id: int, payload: PreferenceUpdate
) -> UserPreference:
    pref = get_or_create_preference(db, user_id)
    if payload.temperature_unit is not None:
        pref.temperature_unit = payload.temperature_unit.value
    if payload.wind_unit is not None:
        pref.wind_unit = payload.wind_unit.value
    db.commit()
    db.refresh(pref)
    return pref


def list_saved_locations(db: Session, user_id: int) -> list[SavedLocation]:
    return list(
        db.execute(
            select(SavedLocation)
            .where(SavedLocation.user_id == user_id)
            .order_by(SavedLocation.created_at.asc())
        )
        .scalars()
        .all()
    )


def add_saved_location(
    db: Session, user_id: int, location_id: int
) -> SavedLocation:
    get_location_or_404(db, location_id)  # 404 if the location doesn't exist
    existing = db.execute(
        select(SavedLocation).where(
            SavedLocation.user_id == user_id,
            SavedLocation.location_id == location_id,
        )
    ).scalar_one_or_none()
    if existing is not None:
        return existing
    saved = SavedLocation(user_id=user_id, location_id=location_id)
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


def remove_saved_location(db: Session, user_id: int, location_id: int) -> None:
    saved = db.execute(
        select(SavedLocation).where(
            SavedLocation.user_id == user_id,
            SavedLocation.location_id == location_id,
        )
    ).scalar_one_or_none()
    if saved is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Saved location not found"
        )
    db.delete(saved)
    db.commit()


def list_thresholds(db: Session, user_id: int) -> list[AlertThreshold]:
    return list(
        db.execute(
            select(AlertThreshold)
            .where(AlertThreshold.user_id == user_id)
            .order_by(AlertThreshold.created_at.asc())
        )
        .scalars()
        .all()
    )


def add_threshold(
    db: Session, user_id: int, payload: AlertThresholdCreate
) -> AlertThreshold:
    if payload.metric not in METRIC_COLUMNS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown metric '{payload.metric}'",
        )
    threshold = AlertThreshold(
        user_id=user_id,
        metric=payload.metric,
        comparator=payload.comparator.value,
        value=payload.value,
        active=payload.active,
    )
    db.add(threshold)
    db.commit()
    db.refresh(threshold)
    return threshold


def remove_threshold(db: Session, user_id: int, threshold_id: int) -> None:
    threshold = db.execute(
        select(AlertThreshold).where(
            AlertThreshold.id == threshold_id,
            AlertThreshold.user_id == user_id,
        )
    ).scalar_one_or_none()
    if threshold is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Threshold not found"
        )
    db.delete(threshold)
    db.commit()
