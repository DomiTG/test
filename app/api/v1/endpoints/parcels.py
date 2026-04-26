from __future__ import annotations

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.parcel import Parcel
from app.schemas.parcel import ParcelResponse, ZoningAreaResponse, PlanningLimitResponse
from app.gis.spatial_queries import get_zoning_for_parcel, get_limits_for_parcel

router = APIRouter(prefix="/parcels", tags=["parcels"])


@router.get("/{parcel_id}", response_model=ParcelResponse)
def get_parcel(parcel_id: UUID, db: Session = Depends(get_db)):
    """Get parcel details by ID."""
    parcel = db.get(Parcel, parcel_id)
    if parcel is None:
        raise HTTPException(status_code=404, detail=f"Parcel {parcel_id} not found")
    return parcel


@router.get("/{parcel_id}/zoning", response_model=list[ZoningAreaResponse])
def get_parcel_zoning(parcel_id: UUID, db: Session = Depends(get_db)):
    """Get zoning areas that intersect with the given parcel."""
    parcel = db.get(Parcel, parcel_id)
    if parcel is None:
        raise HTTPException(status_code=404, detail=f"Parcel {parcel_id} not found")
    return get_zoning_for_parcel(db, str(parcel_id))


@router.get("/{parcel_id}/limits", response_model=list[PlanningLimitResponse])
def get_parcel_limits(parcel_id: UUID, db: Session = Depends(get_db)):
    """Get planning limits that intersect with the given parcel."""
    parcel = db.get(Parcel, parcel_id)
    if parcel is None:
        raise HTTPException(status_code=404, detail=f"Parcel {parcel_id} not found")
    return get_limits_for_parcel(db, str(parcel_id))
