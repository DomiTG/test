from __future__ import annotations

from datetime import datetime
from uuid import UUID
from pydantic import BaseModel


class ParcelResponse(BaseModel):
    id: UUID
    parcel_number: str
    parcel_type: str | None
    land_use: str | None
    land_use_code: str | None
    area_m2: float | None
    ruian_id: int | None
    cadastral_area_id: UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ZoningAreaResponse(BaseModel):
    id: UUID
    zone_code: str | None
    zone_name: str | None
    zone_category: str | None
    allowed_uses: dict | None
    prohibited_uses: dict | None

    model_config = {"from_attributes": True}


class PlanningLimitResponse(BaseModel):
    id: UUID
    limit_type: str | None
    limit_name: str | None
    description: str | None
    severity: str

    model_config = {"from_attributes": True}
