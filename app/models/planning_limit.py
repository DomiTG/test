from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, ForeignKey, func, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry
import enum
from app.db.base import Base


class LimitSeverity(str, enum.Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class PlanningLimit(Base):
    __tablename__ = "planning_limits"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    planning_layer_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("planning_layers.id"), nullable=True)
    limit_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    limit_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    severity: Mapped[LimitSeverity] = mapped_column(
        SAEnum(LimitSeverity, name="limit_severity_enum"),
        default=LimitSeverity.INFO,
        nullable=False,
    )
    geom = mapped_column(Geometry(geometry_type="GEOMETRY", srid=5514), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    planning_layer: Mapped["PlanningLayer | None"] = relationship(back_populates="planning_limits")
