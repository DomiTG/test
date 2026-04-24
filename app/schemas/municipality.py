from __future__ import annotations

from datetime import datetime
from uuid import UUID
from pydantic import BaseModel


class MunicipalityResponse(BaseModel):
    id: UUID
    name: str
    code: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
