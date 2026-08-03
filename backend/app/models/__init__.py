"""ORM models package.

Importing the model modules here registers them on ``Base.metadata`` so that
``init_db`` can create every table. Requirement PRs append their models.
"""

from app.models.location import Location
from app.models.observation import Observation

__all__ = ["Location", "Observation"]
