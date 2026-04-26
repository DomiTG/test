from __future__ import annotations

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.source import SourceRegisterRequest, SourceResponse, ImportResponse
from app.services.source_service import register_source, trigger_import
from app.models.source_document import SourceDocument

router = APIRouter(prefix="/sources", tags=["sources"])


@router.post("/register", response_model=SourceResponse, status_code=201)
def register_source_endpoint(payload: SourceRegisterRequest, db: Session = Depends(get_db)):
    """Register a new GIS data source for later import."""
    source = register_source(db, payload.model_dump())
    return source


@router.post("/{source_id}/import", response_model=ImportResponse)
def import_source_endpoint(source_id: UUID, db: Session = Depends(get_db)):
    """Trigger import of a registered source."""
    source = db.get(SourceDocument, source_id)
    if source is None:
        raise HTTPException(status_code=404, detail=f"Source {source_id} not found")
    updated = trigger_import(db, str(source_id))
    return ImportResponse(
        source_id=updated.id,
        status=updated.status,
        message=updated.error_message or "Import completed successfully",
    )
