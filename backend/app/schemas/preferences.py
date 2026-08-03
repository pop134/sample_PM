"""Schemas for user preferences, saved locations and alert thresholds (WBS 1.6.1)."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.preferences import Comparator, TemperatureUnit, WindUnit
from app.schemas.location import LocationOut


class PreferenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    temperature_unit: TemperatureUnit
    wind_unit: WindUnit
    updated_at: datetime | None = None


class PreferenceUpdate(BaseModel):
    temperature_unit: TemperatureUnit | None = None
    wind_unit: WindUnit | None = None


class SavedLocationCreate(BaseModel):
    location_id: int


class SavedLocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location: LocationOut
    created_at: datetime


class AlertThresholdCreate(BaseModel):
    metric: str = Field(examples=["temperature"])
    comparator: Comparator = Field(examples=[Comparator.GT])
    value: float = Field(examples=[35.0])
    active: bool = True


class AlertThresholdOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    metric: str
    comparator: Comparator
    value: float
    active: bool
    created_at: datetime
