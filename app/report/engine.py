from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from sqlalchemy.orm import Session
from app.core.logging import get_logger
from app.scoring.buildability import assess_buildability
from app.scoring.risk import aggregate_risk

logger = get_logger(__name__)


class ReportEngine:
    """Builds structured due-diligence report JSON from pre-fetched data objects."""

    VERSION = "1.0"

    def __init__(self, db: Session | None) -> None:
        self.db = db

    def build_report(
        self,
        report_id: str,
        input_address: str | None,
        input_parcel_number: str | None,
        input_cadastral_area: str | None,
        parcel: Any | None,
        buildings: list[Any],
        units: list[Any],
        cadastral_area: Any | None,
        municipality: Any | None,
        zoning_areas: list[Any],
        limits: list[Any],
    ) -> dict[str, Any]:
        """
        Construct the full report dict.

        Works with db=None (all data passed in as arguments).
        Returns a report dict with data_gaps populated for any missing information.
        """
        data_gaps: list[str] = []
        generated_at = datetime.now(timezone.utc).isoformat()

        # --- Property identification ---
        property_found = parcel is not None
        if not property_found:
            data_gaps.append("parcel_not_found")

        property_id_section: dict[str, Any] = {
            "found": property_found,
            "parcel_id": str(parcel.id) if parcel else None,
            "parcel_number": parcel.parcel_number if parcel else None,
            "cadastral_area": cadastral_area.name if cadastral_area else None,
            "note": None if property_found else "Parcel not found in database. Import cadastral data first.",
        }

        # --- Parcel section ---
        parcel_section: dict[str, Any] = {}
        if parcel:
            geom_wkt = None
            if parcel.geom is not None:
                try:
                    from geoalchemy2.shape import to_shape
                    geom_wkt = to_shape(parcel.geom).wkt
                except Exception:
                    geom_wkt = None
            parcel_section = {
                "parcel_number": parcel.parcel_number,
                "area_m2": float(parcel.area_m2) if parcel.area_m2 is not None else None,
                "land_use": parcel.land_use,
                "land_use_code": parcel.land_use_code,
                "geom_wkt": geom_wkt,
            }
        else:
            data_gaps.append("parcel_details_unavailable")

        # --- Buildings ---
        buildings_list = []
        for b in buildings:
            buildings_list.append({
                "id": str(b.id),
                "building_number": b.building_number,
                "building_type": b.building_type,
                "floors_above_ground": b.floors_above_ground,
                "floors_below_ground": b.floors_below_ground,
                "area_m2": float(b.area_m2) if b.area_m2 is not None else None,
                "ruian_id": b.ruian_id,
            })

        # --- Units ---
        units_list = []
        for u in units:
            units_list.append({
                "id": str(u.id),
                "unit_number": u.unit_number,
                "unit_type": u.unit_type,
                "floor": u.floor,
                "area_m2": float(u.area_m2) if u.area_m2 is not None else None,
                "ruian_id": u.ruian_id,
            })

        # --- Cadastre section ---
        if cadastral_area is None:
            data_gaps.append("cadastral_area_not_found")
        cadastre_section = {
            "cadastral_area_name": cadastral_area.name if cadastral_area else None,
            "cadastral_area_code": cadastral_area.code if cadastral_area else None,
            "municipality_name": municipality.name if municipality else None,
        }
        if municipality is None and cadastral_area:
            data_gaps.append("municipality_not_found")

        # --- Zoning ---
        if not zoning_areas:
            data_gaps.append("zoning_data_not_available")

        zones_list = [
            {
                "id": str(z.id),
                "zone_code": z.zone_code,
                "zone_name": z.zone_name,
                "zone_category": z.zone_category,
                "allowed_uses": z.allowed_uses,
                "prohibited_uses": z.prohibited_uses,
            }
            for z in zoning_areas
        ]

        dominant_zone = None
        coverage_pct: dict[str, float] = {}
        if zoning_areas and parcel and self.db is not None:
            try:
                from app.gis.spatial_queries import get_dominant_zone, calculate_zone_coverage
                dom = get_dominant_zone(self.db, str(parcel.id))
                if dom:
                    dominant_zone = {
                        "zone_code": dom.zone_code,
                        "zone_name": dom.zone_name,
                        "zone_category": dom.zone_category,
                    }
                coverage_pct = calculate_zone_coverage(self.db, str(parcel.id))
            except Exception as exc:
                logger.warning("Could not compute zone coverage: %s", exc)
        elif zoning_areas and len(zoning_areas) == 1:
            z = zoning_areas[0]
            dominant_zone = {"zone_code": z.zone_code, "zone_name": z.zone_name, "zone_category": z.zone_category}
            coverage_pct = {z.zone_code or str(z.id): 100.0}

        zoning_section = {
            "zones": zones_list,
            "dominant_zone": dominant_zone,
            "coverage_percent": coverage_pct,
        }

        # --- Territorial limits ---
        if not limits:
            data_gaps.append("planning_limits_not_available")

        limits_list = [
            {
                "id": str(lim.id),
                "limit_type": lim.limit_type,
                "limit_name": lim.limit_name,
                "description": lim.description,
                "severity": str(lim.severity.value) if hasattr(lim.severity, "value") else str(lim.severity),
            }
            for lim in limits
        ]
        max_severity = aggregate_risk(limits)

        limits_section = {
            "limits": limits_list,
            "max_severity": max_severity,
        }

        # --- Buildability ---
        buildability = assess_buildability(parcel, zoning_areas, limits)

        # --- Source register ---
        source_register: list[dict] = []
        if self.db is not None:
            try:
                from app.models.source_document import SourceDocument
                from sqlalchemy import select
                sources = list(self.db.scalars(select(SourceDocument)).all())
                source_register = [
                    {
                        "id": str(s.id),
                        "name": s.name,
                        "source_type": str(s.source_type.value) if hasattr(s.source_type, "value") else str(s.source_type),
                        "status": str(s.status.value) if hasattr(s.status, "value") else str(s.status),
                        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
                    }
                    for s in sources
                ]
            except Exception as exc:
                logger.warning("Could not fetch source register: %s", exc)

        # --- Quality control ---
        geometry_valid: bool | None = None
        if parcel and parcel.geom is not None:
            try:
                from geoalchemy2.shape import to_shape
                geometry_valid = to_shape(parcel.geom).is_valid
            except Exception:
                geometry_valid = None

        total_fields = 7
        filled_fields = sum([
            property_found,
            bool(parcel_section),
            bool(buildings_list),
            bool(cadastral_area),
            bool(municipality),
            bool(zoning_areas),
            bool(limits),
        ])
        data_completeness = round(filled_fields / total_fields, 2)

        status = "completed" if not data_gaps else "partial"
        if not property_found:
            status = "partial"

        report: dict[str, Any] = {
            "report_metadata": {
                "report_id": report_id,
                "generated_at": generated_at,
                "version": self.VERSION,
                "status": status,
            },
            "input": {
                "address": input_address,
                "parcel_number": input_parcel_number,
                "cadastral_area": input_cadastral_area,
            },
            "property_identification": property_id_section,
            "parcel": parcel_section,
            "buildings": buildings_list,
            "units": units_list,
            "cadastre": cadastre_section,
            "zoning": zoning_section,
            "territorial_limits": limits_section,
            "buildability_assessment": buildability,
            "ai_summary": {
                "note": "AI summary not available - external AI service not configured",
                "placeholder": True,
            },
            "source_register": source_register,
            "quality_control": {
                "data_completeness": data_completeness,
                "geometry_valid": geometry_valid,
                "sources_count": len(source_register),
            },
            "data_gaps": data_gaps,
            "report_outputs": {
                "json_available": True,
                "pdf_available": status == "completed",
                "pdf_note": "PDF generation requires completed report" if status != "completed" else None,
            },
        }
        return report
