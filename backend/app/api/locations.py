"""Location endpoints (WBS 1.2.2)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import require_admin
from app.models.location import Location
from app.models.user import User
from app.schemas.common import Page
from app.schemas.location import LocationCreate, LocationOut
from app.services.weather_service import get_location_or_404

router = APIRouter(prefix="/locations", tags=["locations"])


@router.get("", response_model=Page[LocationOut], summary="List tracked locations")
def list_locations(
    q: str | None = Query(default=None, description="Filter by name (substring)"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> Page[LocationOut]:
    stmt = select(Location)
    count_stmt = select(func.count()).select_from(Location)
    if q:
        stmt = stmt.where(Location.name.ilike(f"%{q}%"))
        count_stmt = count_stmt.where(Location.name.ilike(f"%{q}%"))
    total = db.scalar(count_stmt) or 0
    rows = (
        db.execute(
            stmt.order_by(Location.name).offset((page - 1) * size).limit(size)
        )
        .scalars()
        .all()
    )
    return Page.create(
        [LocationOut.model_validate(r) for r in rows], total, page, size
    )


@router.get("/{location_id}", response_model=LocationOut)
def get_location(location_id: int, db: Session = Depends(get_db)) -> Location:
    return get_location_or_404(db, location_id)


@router.post(
    "",
    response_model=LocationOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add a tracked location (admin only)",
)
def create_location(
    payload: LocationCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> Location:
    dup = db.execute(
        select(Location).where(
            Location.latitude == payload.latitude,
            Location.longitude == payload.longitude,
        )
    ).scalar_one_or_none()
    if dup is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A location with these coordinates already exists",
        )
    location = Location(**payload.model_dump())
    db.add(location)
    db.commit()
    db.refresh(location)
    return location
