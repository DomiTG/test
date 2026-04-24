from __future__ import annotations

import uuid
from typing import Any
import requests
from shapely.geometry import shape as shapely_shape
from sqlalchemy.orm import Session
from app.importers.base import BaseImporter
from app.gis.reprojection import reproject_geometry
from app.core.logging import get_logger

logger = get_logger(__name__)


class WFSImporter(BaseImporter):
    """
    Importer for OGC WFS (Web Feature Service) endpoints.

    Downloads features from a WFS endpoint and imports them into the parcels table.
    """

    def __init__(self, db: Session | None, layer_name: str | None = None, srid_source: int = 4326, wfs_version: str = "2.0.0") -> None:
        super().__init__(db)
        self.layer_name = layer_name
        self.srid_source = srid_source
        self.wfs_version = wfs_version

    def import_file(self, path: str, source_id: Any | None) -> int:
        """
        For WFS, `path` is treated as the WFS URL.

        Raises:
            ImportError: If URL is unreachable or returns invalid data.
        """
        return self.import_url(path, source_id)

    def import_url(self, url: str, source_id: Any | None) -> int:
        """
        Download features from a WFS URL and import into the database.

        Raises:
            ImportError: If URL is unreachable or response is invalid.
        """
        if not url:
            raise ImportError("WFS URL must not be empty")

        params = {
            "SERVICE": "WFS",
            "VERSION": self.wfs_version,
            "REQUEST": "GetFeature",
            "OUTPUTFORMAT": "application/json",
        }
        if self.layer_name:
            params["TYPENAMES"] = self.layer_name

        logger.info("Downloading WFS features from %s (layer=%s)", url, self.layer_name)
        try:
            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
        except requests.exceptions.ConnectionError as exc:
            raise ImportError(f"WFS URL unreachable: {url} — {exc}") from exc
        except requests.exceptions.HTTPError as exc:
            raise ImportError(f"WFS request failed with HTTP {response.status_code}: {url}") from exc
        except requests.exceptions.Timeout as exc:
            raise ImportError(f"WFS request timed out: {url}") from exc

        try:
            geojson_data = response.json()
        except Exception as exc:
            raise ImportError(f"WFS response is not valid JSON: {exc}") from exc

        if geojson_data.get("type") != "FeatureCollection":
            raise ImportError(f"WFS response is not a FeatureCollection: {geojson_data.get('type')}")

        features = geojson_data.get("features", [])
        if not features:
            logger.warning("WFS returned no features from %s", url)
            return 0

        if self.db is None:
            logger.info("db=None: dry-run, %d features from WFS %s", len(features), url)
            return len(features)

        imported = 0
        for feature in features:
            try:
                self._import_feature(feature, source_id)
                imported += 1
            except Exception as exc:
                logger.warning("Skipping WFS feature: %s", exc)

        self.db.commit()
        logger.info("Imported %d/%d features from WFS %s", imported, len(features), url)
        return imported

    def _import_feature(self, feature: dict, source_id: Any | None) -> None:
        from app.models.parcel import Parcel
        from geoalchemy2.shape import from_shape
        import shapely.wkt as swkt

        geom_data = feature.get("geometry")
        if not geom_data:
            raise ImportError("WFS feature has no geometry")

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
            land_use_code=props.get("land_use_code"),
            parcel_type=props.get("parcel_type") or props.get("druh_pozemku"),
            area_m2=props.get("area_m2") or props.get("vymera"),
            geom=from_shape(swkt.loads(geom_wkt), srid=5514),
        )
        self.db.add(parcel)
