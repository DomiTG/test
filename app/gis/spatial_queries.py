from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy.orm import Session
from sqlalchemy import select, func as sqlfunc
from geoalchemy2.functions import ST_Intersects, ST_Area, ST_Intersection
from app.core.logging import get_logger

if TYPE_CHECKING:
    from app.models.parcel import Parcel
    from app.models.zoning_area import ZoningArea
    from app.models.planning_limit import PlanningLimit

logger = get_logger(__name__)


def get_zoning_for_parcel(db: Session, parcel_id: str) -> list:
    """Return all ZoningArea records that intersect the given parcel."""
    from app.models.parcel import Parcel
    from app.models.zoning_area import ZoningArea

    parcel = db.get(Parcel, parcel_id)
    if parcel is None or parcel.geom is None:
        return []

    stmt = select(ZoningArea).where(
        ST_Intersects(ZoningArea.geom, parcel.geom)
    )
    return list(db.scalars(stmt).all())


def get_limits_for_parcel(db: Session, parcel_id: str) -> list:
    """Return all PlanningLimit records that intersect the given parcel."""
    from app.models.parcel import Parcel
    from app.models.planning_limit import PlanningLimit

    parcel = db.get(Parcel, parcel_id)
    if parcel is None or parcel.geom is None:
        return []

    stmt = select(PlanningLimit).where(
        ST_Intersects(PlanningLimit.geom, parcel.geom)
    )
    return list(db.scalars(stmt).all())


def calculate_zone_coverage(db: Session, parcel_id: str) -> dict[str, float]:
    """Return dict of zone_code -> coverage percentage for a parcel."""
    from app.models.parcel import Parcel
    from app.models.zoning_area import ZoningArea

    parcel = db.get(Parcel, parcel_id)
    if parcel is None or parcel.geom is None:
        return {}

    total_area = db.scalar(
        select(ST_Area(parcel.geom))
    )
    if not total_area or total_area == 0:
        return {}

    zones = get_zoning_for_parcel(db, parcel_id)
    coverage: dict[str, float] = {}
    for zone in zones:
        if zone.geom is None:
            continue
        intersection_area = db.scalar(
            select(ST_Area(ST_Intersection(parcel.geom, zone.geom)))
        )
        if intersection_area and total_area > 0:
            pct = round((intersection_area / total_area) * 100, 2)
            key = zone.zone_code or str(zone.id)
            coverage[key] = coverage.get(key, 0.0) + pct

    return coverage


def get_dominant_zone(db: Session, parcel_id: str):
    """Return the ZoningArea with greatest intersection area, or None."""
    from app.models.parcel import Parcel
    from app.models.zoning_area import ZoningArea

    parcel = db.get(Parcel, parcel_id)
    if parcel is None or parcel.geom is None:
        return None

    zones = get_zoning_for_parcel(db, parcel_id)
    if not zones:
        return None

    best_zone = None
    best_area = 0.0
    for zone in zones:
        if zone.geom is None:
            continue
        area = db.scalar(
            select(ST_Area(ST_Intersection(parcel.geom, zone.geom)))
        )
        if area and area > best_area:
            best_area = area
            best_zone = zone

    return best_zone


def aggregate_risk_severity(limits: list) -> str:
    """Return the highest severity string from a list of PlanningLimit objects."""
    order = {"CRITICAL": 3, "WARNING": 2, "INFO": 1}
    best = "NONE"
    best_rank = 0
    for lim in limits:
        sev = str(lim.severity.value) if hasattr(lim.severity, "value") else str(lim.severity)
        rank = order.get(sev, 0)
        if rank > best_rank:
            best_rank = rank
            best = sev
    return best


def calculate_confidence_score(data_gaps: list[str]) -> float:
    """Return a confidence score 0-1 based on number of data gaps."""
    if not data_gaps:
        return 1.0
    penalty_per_gap = 0.15
    score = max(0.0, 1.0 - len(data_gaps) * penalty_per_gap)
    return round(score, 2)
