from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db.session import get_db
from app.models.municipality import Municipality
from app.schemas.municipality import MunicipalityResponse

router = APIRouter(prefix="/municipalities", tags=["municipalities"])


@router.get("/", response_model=list[MunicipalityResponse])
def list_municipalities(db: Session = Depends(get_db)):
    """List all municipalities stored in the database."""
    return list(db.scalars(select(Municipality).order_by(Municipality.name)).all())
