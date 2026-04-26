from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID
from pydantic import BaseModel
from app.models.source_document import SourceType, SourceStatus


class SourceRegisterRequest(BaseModel):
    name: str
    description: str | None = None
    source_type: SourceType
    url: str | None = None
    local_path: str | None = None
    layer_name: str | None = None
    srid_source: int | None = None
    metadata_: dict[str, Any] | None = None


class SourceResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    source_type: SourceType
    url: str | None
    local_path: str | None
    file_hash: str | None
    status: SourceStatus
    error_message: str | None
    layer_name: str | None
    srid_source: int | None
    metadata_: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ImportResponse(BaseModel):
    source_id: UUID
    status: SourceStatus
    message: str
