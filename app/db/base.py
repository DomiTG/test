from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models here so Alembic can detect them
from app.models import (  # noqa: E402, F401
    municipality,
    cadastral_area,
    address_point,
    parcel,
    building,
    unit,
    source_document,
    planning_layer,
    zoning_area,
    planning_limit,
    zoning_regulation,
    report,
)
