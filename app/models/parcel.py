from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, BigInteger, Numeric, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from app.db.base import Base


class Parcel(Base):
    __tablename__ = "parcels"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cadastral_area_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("cadastral_areas.id"), nullable=True)
    parcel_number: Mapped[str] = mapped_column(String(50), nullable=False)
    parcel_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    land_use: Mapped[str | None] = mapped_column(String(255), nullable=True)
    land_use_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    area_m2: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    geom = mapped_column(Geometry(geometry_type="GEOMETRY", srid=5514), nullable=True)
    ruian_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    cadastral_area: Mapped["CadastralArea | None"] = relationship(back_populates="parcels")
    buildings: Mapped[list["Building"]] = relationship(back_populates="parcel")
    reports: Mapped[list["Report"]] = relationship(back_populates="parcel")
