"""User preferences, saved locations & alert thresholds — all behind auth (WBS 1.6.1)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.preferences import (
    AlertThresholdCreate,
    AlertThresholdOut,
    PreferenceOut,
    PreferenceUpdate,
    SavedLocationCreate,
    SavedLocationOut,
)
from app.services import preferences_service as svc

router = APIRouter(prefix="/preferences", tags=["preferences"])


# --- units -----------------------------------------------------------------
@router.get("", response_model=PreferenceOut, summary="Get my preferences")
def get_preferences(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> PreferenceOut:
    pref = svc.get_or_create_preference(db, user.id)
    return PreferenceOut.model_validate(pref)


@router.put("", response_model=PreferenceOut, summary="Update my preferences")
def update_preferences(
    payload: PreferenceUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PreferenceOut:
    pref = svc.update_preference(db, user.id, payload)
    return PreferenceOut.model_validate(pref)


# --- saved locations -------------------------------------------------------
@router.get(
    "/locations",
    response_model=list[SavedLocationOut],
    summary="List my saved locations",
)
def list_saved(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[SavedLocationOut]:
    return [
        SavedLocationOut.model_validate(s)
        for s in svc.list_saved_locations(db, user.id)
    ]


@router.post(
    "/locations",
    response_model=SavedLocationOut,
    status_code=status.HTTP_201_CREATED,
    summary="Save a location",
)
def add_saved(
    payload: SavedLocationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SavedLocationOut:
    saved = svc.add_saved_location(db, user.id, payload.location_id)
    return SavedLocationOut.model_validate(saved)


@router.delete(
    "/locations/{location_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove a saved location",
)
def remove_saved(
    location_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    svc.remove_saved_location(db, user.id, location_id)


# --- alert thresholds ------------------------------------------------------
@router.get(
    "/alerts",
    response_model=list[AlertThresholdOut],
    summary="List my alert thresholds",
)
def list_thresholds(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[AlertThresholdOut]:
    return [
        AlertThresholdOut.model_validate(t) for t in svc.list_thresholds(db, user.id)
    ]


@router.post(
    "/alerts",
    response_model=AlertThresholdOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create an alert threshold",
)
def add_threshold(
    payload: AlertThresholdCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AlertThresholdOut:
    threshold = svc.add_threshold(db, user.id, payload)
    return AlertThresholdOut.model_validate(threshold)


@router.delete(
    "/alerts/{threshold_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an alert threshold",
)
def remove_threshold(
    threshold_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    svc.remove_threshold(db, user.id, threshold_id)
