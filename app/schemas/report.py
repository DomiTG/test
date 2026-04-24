from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID
from pydantic import BaseModel
from app.models.report import ReportStatus


class ReportCreateRequest(BaseModel):
    input_address: str | None = None
    input_parcel_number: str | None = None
    input_cadastral_area: str | None = None


class ReportResponse(BaseModel):
    id: UUID
    input_address: str | None
    input_parcel_number: str | None
    input_cadastral_area: str | None
    parcel_id: UUID | None
    status: ReportStatus
    error_message: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ReportDetailResponse(BaseModel):
    id: UUID
    status: ReportStatus
    report_json: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
