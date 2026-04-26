from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, BigInteger, Integer, Numeric, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from app.db.base import Base


class Building(Base):
    __tablename__ = "buildings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    parcel_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("parcels.id"), nullable=True)
    cadastral_area_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("cadastral_areas.id"), nullable=True)
    building_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    building_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    floors_above_ground: Mapped[int | None] = mapped_column(Integer, nullable=True)
    floors_below_ground: Mapped[int | None] = mapped_column(Integer, nullable=True)
    area_m2: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    geom = mapped_column(Geometry(geometry_type="POLYGON", srid=5514), nullable=True)
    ruian_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    parcel: Mapped["Parcel | None"] = relationship(back_populates="buildings")
    cadastral_area: Mapped["CadastralArea | None"] = relationship(back_populates="buildings")
    units: Mapped[list["Unit"]] = relationship(back_populates="building")
