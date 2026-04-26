from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
from app.db.base import Base


class ZoningArea(Base):
    __tablename__ = "zoning_areas"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    planning_layer_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("planning_layers.id"), nullable=True)
    zone_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    zone_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    zone_category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    allowed_uses: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    prohibited_uses: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    geom = mapped_column(Geometry(geometry_type="GEOMETRY", srid=5514), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    planning_layer: Mapped["PlanningLayer | None"] = relationship(back_populates="zoning_areas")
    zoning_regulations: Mapped[list["ZoningRegulation"]] = relationship(back_populates="zoning_area")
