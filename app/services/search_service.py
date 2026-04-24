from __future__ import annotations

from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from app.models.address_point import AddressPoint
from app.models.parcel import Parcel
from app.models.cadastral_area import CadastralArea
from app.core.logging import get_logger

logger = get_logger(__name__)


def search_addresses(db: Session, query: str, limit: int = 20) -> list[dict]:
    """Full-text search over address_points by street, city, house_number."""
    q = f"%{query}%"
    stmt = (
        select(AddressPoint)
        .where(
            or_(
                AddressPoint.street.ilike(q),
                AddressPoint.city.ilike(q),
                AddressPoint.house_number.ilike(q),
            )
        )
        .limit(limit)
    )
    rows = db.scalars(stmt).all()
    results = []
    for ap in rows:
        parts = [ap.street, ap.house_number, ap.orientation_number, ap.city, ap.postal_code]
        full = ", ".join(p for p in parts if p)
        results.append({
            "id": str(ap.id),
            "street": ap.street,
            "house_number": ap.house_number,
            "orientation_number": ap.orientation_number,
            "city": ap.city,
            "postal_code": ap.postal_code,
            "ruian_id": ap.ruian_id,
            "full_address": full,
        })
    return results


def search_parcels(db: Session, query: str, limit: int = 20) -> list[dict]:
    """Search parcels by parcel_number and optionally cadastral_area name."""
    q = f"%{query}%"
    stmt = (
        select(Parcel, CadastralArea)
        .outerjoin(CadastralArea, Parcel.cadastral_area_id == CadastralArea.id)
        .where(
            or_(
                Parcel.parcel_number.ilike(q),
                CadastralArea.name.ilike(q),
                CadastralArea.code.ilike(q),
            )
        )
        .limit(limit)
    )
    rows = db.execute(stmt).all()
    results = []
    for parcel, ca in rows:
        results.append({
            "id": str(parcel.id),
            "parcel_number": parcel.parcel_number,
            "cadastral_area_name": ca.name if ca else None,
            "cadastral_area_code": ca.code if ca else None,
            "land_use": parcel.land_use,
            "area_m2": float(parcel.area_m2) if parcel.area_m2 else None,
        })
    return results
