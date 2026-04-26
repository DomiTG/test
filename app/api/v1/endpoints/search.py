from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.search_service import search_addresses, search_parcels

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/address")
def search_address(q: str = Query(..., min_length=2), db: Session = Depends(get_db)):
    """Search address points by free-text query (street, city, house number)."""
    return search_addresses(db, q)


@router.get("/parcel")
def search_parcel(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    """Search parcels by parcel number or cadastral area name."""
    return search_parcels(db, q)
