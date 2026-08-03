"""Location request/response schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LocationBase(BaseModel):
    name: str = Field(examples=["London"])
    latitude: float = Field(ge=-90, le=90, examples=[51.5074])
    longitude: float = Field(ge=-180, le=180, examples=[-0.1278])
    country: str | None = Field(default=None, examples=["GB"])
    timezone: str | None = Field(default=None, examples=["Europe/London"])


class LocationCreate(LocationBase):
    pass


class LocationOut(LocationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
