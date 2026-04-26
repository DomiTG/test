from __future__ import annotations

from pyproj import Transformer
from shapely import wkt as shapely_wkt
from shapely.ops import transform
from app.core.logging import get_logger

logger = get_logger(__name__)


def reproject_geometry(geom_wkt: str, from_srid: int, to_srid: int = 5514) -> str:
    """Reproject a WKT geometry from from_srid to to_srid. Returns WKT string."""
    if from_srid == to_srid:
        return geom_wkt

    transformer = Transformer.from_crs(
        f"EPSG:{from_srid}",
        f"EPSG:{to_srid}",
        always_xy=True,
    )
    geom = shapely_wkt.loads(geom_wkt)
    reprojected = transform(transformer.transform, geom)
    result = reprojected.wkt
    logger.debug("Reprojected geometry from EPSG:%s to EPSG:%s", from_srid, to_srid)
    return result
