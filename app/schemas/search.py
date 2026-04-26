from __future__ import annotations

from uuid import UUID
from pydantic import BaseModel


class AddressSearchResult(BaseModel):
    id: UUID
    street: str | None
    house_number: str | None
    orientation_number: str | None
    city: str | None
    postal_code: str | None
    ruian_id: int | None
    full_address: str

    model_config = {"from_attributes": True}


class ParcelSearchResult(BaseModel):
    id: UUID
    parcel_number: str
    cadastral_area_name: str | None
    cadastral_area_code: str | None
    land_use: str | None
    area_m2: float | None

    model_config = {"from_attributes": True}
