from __future__ import annotations

import json
import uuid
from typing import Any
from sqlalchemy.orm import Session
from shapely.geometry import shape
from shapely import wkt as shapely_wkt
from app.importers.base import BaseImporter
from app.gis.reprojection import reproject_geometry
from app.core.logging import get_logger

logger = get_logger(__name__)

# Default source SRID for GeoJSON (WGS84 per RFC 7946)
GEOJSON_DEFAULT_SRID = 4326


class GeoJSONImporter(BaseImporter):
    """Importer for GeoJSON files. Reprojects features to EPSG:5514 before storing."""

    def __init__(self, db: Session | None, target_table: str = "parcels", srid_source: int = GEOJSON_DEFAULT_SRID) -> None:
        super().__init__(db)
        self.target_table = target_table
        self.srid_source = srid_source

    def import_file(self, path: str, source_id: Any | None) -> int:
        """
        Parse a GeoJSON file, reproject geometries to EPSG:5514, and store in DB.

        Raises:
            ImportError: If file does not exist or is invalid GeoJSON.
        """
        self.validate_file_exists(path)
        file_hash = self.compute_file_hash(path)
        logger.info("Importing GeoJSON from %s (hash: %s)", path, file_hash)

        with open(path, "r", encoding="utf-8") as f:
            try:
                geojson_data = json.load(f)
            except json.JSONDecodeError as exc:
                raise ImportError(f"Invalid GeoJSON file {path}: {exc}") from exc

        if geojson_data.get("type") != "FeatureCollection":
            raise ImportError(f"Expected FeatureCollection, got: {geojson_data.get('type')}")

        features = geojson_data.get("features", [])
        if not features:
            logger.warning("GeoJSON file %s contains no features", path)
            return 0

        if self.db is None:
            # Dry-run mode: validate and count features without writing to DB
            logger.info("db=None: dry-run, parsed %d features from %s", len(features), path)
            return len(features)

        imported = 0
        for feature in features:
            try:
                self._import_feature(feature, source_id)
                imported += 1
            except Exception as exc:
                logger.warning("Skipping feature due to error: %s", exc)

        self.db.commit()
        logger.info("Imported %d/%d features from %s", imported, len(features), path)
        return imported

    def _import_feature(self, feature: dict, source_id: Any | None) -> None:
        """Import a single GeoJSON feature into the parcels table."""
        from app.models.parcel import Parcel
        from geoalchemy2.shape import from_shape
        from shapely.geometry import shape as shapely_shape

        geom_data = feature.get("geometry")
        if not geom_data:
            raise ImportError("Feature has no geometry")

        shapely_geom = shapely_shape(geom_data)
        if not shapely_geom.is_valid:
            shapely_geom = shapely_geom.buffer(0)

        geom_wkt = shapely_geom.wkt
        if self.srid_source != 5514:
            geom_wkt = reproject_geometry(geom_wkt, from_srid=self.srid_source, to_srid=5514)

        props = feature.get("properties") or {}
        parcel = Parcel(
            id=uuid.uuid4(),
            parcel_number=str(props.get("parcel_number", props.get("cislo_parcely", "unknown"))),
            land_use=props.get("land_use") or props.get("zpusob_vyuziti"),
            land_use_code=props.get("land_use_code") or props.get("kod_zpusobu_vyuziti"),
            parcel_type=props.get("parcel_type") or props.get("druh_pozemku"),
            area_m2=props.get("area_m2") or props.get("vymera"),
            geom=from_shape(
                __import__("shapely.wkt", fromlist=["loads"]).loads(geom_wkt),
                srid=5514,
            ),
        )
        self.db.add(parcel)
