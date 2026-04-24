from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from app.db.base import Base


class CadastralArea(Base):
    __tablename__ = "cadastral_areas"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    municipality_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("municipalities.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    geom = mapped_column(Geometry(geometry_type="POLYGON", srid=5514), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    municipality: Mapped["Municipality | None"] = relationship(back_populates="cadastral_areas")
    parcels: Mapped[list["Parcel"]] = relationship(back_populates="cadastral_area")
    address_points: Mapped[list["AddressPoint"]] = relationship(back_populates="cadastral_area")
    buildings: Mapped[list["Building"]] = relationship(back_populates="cadastral_area")
