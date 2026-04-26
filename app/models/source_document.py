from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Text, Integer, func, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from app.db.base import Base


class SourceType(str, enum.Enum):
    GEOJSON = "GEOJSON"
    GEOPACKAGE = "GEOPACKAGE"
    SHAPEFILE = "SHAPEFILE"
    WFS = "WFS"
    RUIAN = "RUIAN"
    CUZK = "CUZK"


class SourceStatus(str, enum.Enum):
    REGISTERED = "REGISTERED"
    DOWNLOADING = "DOWNLOADING"
    DOWNLOADED = "DOWNLOADED"
    IMPORTING = "IMPORTING"
    IMPORTED = "IMPORTED"
    ERROR = "ERROR"


class SourceDocument(Base):
    __tablename__ = "source_documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_type: Mapped[SourceType] = mapped_column(SAEnum(SourceType, name="source_type_enum"), nullable=False)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    local_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[SourceStatus] = mapped_column(
        SAEnum(SourceStatus, name="source_status_enum"),
        default=SourceStatus.REGISTERED,
        nullable=False,
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    layer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    srid_source: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    planning_layers: Mapped[list["PlanningLayer"]] = relationship(back_populates="source_document")
