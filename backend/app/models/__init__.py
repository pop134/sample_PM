"""ORM models package.

Importing the model modules here registers them on ``Base.metadata`` so that
``init_db`` can create every table. Requirement PRs append their models.
"""

from app.models.alert_event import AlertEvent, AlertKind, AlertSeverity
from app.models.forecast import Forecast
from app.models.location import Location
from app.models.observation import Observation
from app.models.preferences import (
    AlertThreshold,
    Comparator,
    SavedLocation,
    TemperatureUnit,
    UserPreference,
    WindUnit,
)
from app.models.user import User, UserRole

__all__ = [
    "Location",
    "Observation",
    "Forecast",
    "User",
    "UserRole",
    "AlertEvent",
    "AlertKind",
    "AlertSeverity",
    "UserPreference",
    "SavedLocation",
    "AlertThreshold",
    "TemperatureUnit",
    "WindUnit",
    "Comparator",
]
