from __future__ import annotations

import uuid
import os
from typing import Any
from sqlalchemy.orm import Session
from app.models.source_document import SourceDocument, SourceStatus, SourceType
from app.core.logging import get_logger

logger = get_logger(__name__)


def register_source(db: Session, data: dict[str, Any]) -> SourceDocument:
    """Register a new data source document."""
    source = SourceDocument(
        id=uuid.uuid4(),
        name=data["name"],
        description=data.get("description"),
        source_type=data["source_type"],
        url=data.get("url"),
        local_path=data.get("local_path"),
        layer_name=data.get("layer_name"),
        srid_source=data.get("srid_source"),
        metadata_=data.get("metadata_"),
        status=SourceStatus.REGISTERED,
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    logger.info("Registered source: %s (%s)", source.name, source.id)
    return source


def trigger_import(db: Session, source_id: str) -> SourceDocument:
    """Trigger import of a registered source document."""
    source = db.get(SourceDocument, source_id)
    if source is None:
        raise ValueError(f"Source {source_id} not found")

    source.status = SourceStatus.IMPORTING
    db.commit()

    try:
        imported_count = _run_import(db, source)
        source.status = SourceStatus.IMPORTED
        source.error_message = None
        db.commit()
        db.refresh(source)
        logger.info("Import completed for source %s: %d features", source_id, imported_count)
    except ImportError as exc:
        source.status = SourceStatus.ERROR
        source.error_message = str(exc)
        db.commit()
        db.refresh(source)
        logger.error("Import failed for source %s: %s", source_id, exc)

    return source


def _run_import(db: Session, source: SourceDocument) -> int:
    """Dispatch to the correct importer based on source_type."""
    source_type = source.source_type
    path_or_url = source.local_path or source.url

    if not path_or_url:
        raise ImportError(f"Source {source.id} has neither local_path nor url configured")

    if source_type == SourceType.GEOJSON:
        from app.importers.geojson_importer import GeoJSONImporter
        importer = GeoJSONImporter(db=db, srid_source=source.srid_source or 4326)
        return importer.import_file(path_or_url, source.id)
    elif source_type == SourceType.GEOPACKAGE:
        from app.importers.geopackage_importer import GeoPackageImporter
        importer = GeoPackageImporter(db=db, layer_name=source.layer_name, srid_source=source.srid_source)
        return importer.import_file(path_or_url, source.id)
    elif source_type == SourceType.SHAPEFILE:
        from app.importers.shapefile_importer import ShapefileImporter
        importer = ShapefileImporter(db=db, srid_source=source.srid_source)
        return importer.import_file(path_or_url, source.id)
    elif source_type == SourceType.WFS:
        from app.importers.wfs_importer import WFSImporter
        importer = WFSImporter(db=db, layer_name=source.layer_name, srid_source=source.srid_source or 4326)
        return importer.import_url(path_or_url, source.id)
    else:
        raise ImportError(f"Unsupported source type for import: {source_type}. Use RUIAN/CUZK connectors directly.")
