from __future__ import annotations

from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.parcel import Parcel
from app.models.cadastral_area import CadastralArea
from app.models.municipality import Municipality
from app.models.building import Building
from app.models.unit import Unit
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_parcel_by_id(db: Session, parcel_id: str) -> Parcel | None:
    return db.get(Parcel, parcel_id)


def get_parcel_with_context(db: Session, parcel_id: str) -> dict:
    """Return parcel with cadastral_area, municipality, buildings, and units."""
    parcel = db.get(Parcel, parcel_id)
    if parcel is None:
        return {"parcel": None, "cadastral_area": None, "municipality": None, "buildings": [], "units": []}

    cadastral_area = db.get(CadastralArea, parcel.cadastral_area_id) if parcel.cadastral_area_id else None
    municipality = db.get(Municipality, cadastral_area.municipality_id) if (cadastral_area and cadastral_area.municipality_id) else None

    buildings = list(db.scalars(select(Building).where(Building.parcel_id == parcel.id)).all())
    units: list[Unit] = []
    for b in buildings:
        units.extend(db.scalars(select(Unit).where(Unit.building_id == b.id)).all())

    return {
        "parcel": parcel,
        "cadastral_area": cadastral_area,
        "municipality": municipality,
        "buildings": buildings,
        "units": units,
    }
