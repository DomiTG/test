from __future__ import annotations

import uuid
from typing import Any
import fiona
from shapely.geometry import shape as shapely_shape
from sqlalchemy.orm import Session
from app.importers.base import BaseImporter
from app.gis.reprojection import reproject_geometry
from app.core.logging import get_logger

logger = get_logger(__name__)


class GeoPackageImporter(BaseImporter):
    """Importer for GeoPackage (.gpkg) files using Fiona."""

    def __init__(self, db: Session | None, layer_name: str | None = None, srid_source: int | None = None) -> None:
        super().__init__(db)
        self.layer_name = layer_name
        self.srid_source = srid_source

    def import_file(self, path: str, source_id: Any | None) -> int:
        """
        Parse a GeoPackage file and import features into the parcels table.

        Raises:
            ImportError: If file does not exist, is invalid, or import fails.
        """
        self.validate_file_exists(path)
        file_hash = self.compute_file_hash(path)
        logger.info("Importing GeoPackage from %s (hash: %s)", path, file_hash)

        try:
            layers = fiona.listlayers(path)
        except Exception as exc:
            raise ImportError(f"Cannot open GeoPackage {path}: {exc}") from exc

        if not layers:
            raise ImportError(f"GeoPackage {path} contains no layers")

        layer = self.layer_name or layers[0]
        if layer not in layers:
            raise ImportError(f"Layer '{layer}' not found in {path}. Available: {layers}")

        try:
            with fiona.open(path, layer=layer) as src:
                detected_srid = self.srid_source
                if detected_srid is None:
                    crs = src.crs
                    if crs and hasattr(crs, "to_epsg"):
                        detected_srid = crs.to_epsg() or 4326
                    else:
                        detected_srid = 4326
                    logger.info("Auto-detected SRID: %s", detected_srid)

                if self.db is None:
                    count = len(src)
                    logger.info("db=None: dry-run, %d features in %s/%s", count, path, layer)
                    return count

                imported = 0
                for feature in src:
                    try:
                        self._import_feature(feature, detected_srid, source_id)
                        imported += 1
                    except Exception as exc:
                        logger.warning("Skipping feature: %s", exc)

                self.db.commit()
                logger.info("Imported %d features from %s/%s", imported, path, layer)
                return imported
        except fiona.errors.DriverError as exc:
            raise ImportError(f"Fiona cannot open {path}: {exc}") from exc

    def _import_feature(self, feature: Any, srid_source: int, source_id: Any | None) -> None:
        from app.models.parcel import Parcel
        from geoalchemy2.shape import from_shape
        import shapely.wkt as swkt

        geom_data = feature.get("geometry")
        if not geom_data:
            raise ImportError("Feature has no geometry")

        shapely_geom = shapely_shape(geom_data)
        if not shapely_geom.is_valid:
            shapely_geom = shapely_geom.buffer(0)

        geom_wkt = shapely_geom.wkt
        if srid_source != 5514:
            geom_wkt = reproject_geometry(geom_wkt, from_srid=srid_source, to_srid=5514)

        props = feature.get("properties") or {}
        parcel = Parcel(
            id=uuid.uuid4(),
            parcel_number=str(props.get("parcel_number", props.get("cislo_parcely", "unknown"))),
            land_use=props.get("land_use") or props.get("zpusob_vyuziti"),
            land_use_code=props.get("land_use_code"),
            parcel_type=props.get("parcel_type") or props.get("druh_pozemku"),
            area_m2=props.get("area_m2") or props.get("vymera"),
            geom=from_shape(swkt.loads(geom_wkt), srid=5514),
        )
        self.db.add(parcel)
