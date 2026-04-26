from __future__ import annotations

from typing import Any
from app.gis.spatial_queries import calculate_confidence_score

_INSUFFICIENT_DATA_EXPLANATION = "Insufficient data - no zoning information available"


# Zone categories considered buildable by default in Czech territorial planning
_BUILDABLE_CATEGORIES = {
    "BI",   # Bydlení individuální
    "BH",   # Bydlení hromadné
    "BV",   # Bydlení venkovské
    "BC",   # Bydlení v bytových domech
    "BO",   # Bydlení ostatní
    "SM",   # Smíšené území městské
    "SV",   # Smíšené území venkovské
    "SO",   # Smíšené ostatní
    "OB",   # Občanské vybavení
    "OV",   # Občanské vybavení – veřejná infrastruktura
    "OM",   # Občanské vybavení – komerční zařízení
    "VL",   # Výroba a skladování lehká
    "VD",   # Výroba a skladování drobná
    "RZ",   # Rekreace – zahrádky
    "RI",   # Rekreace individuální
}

# Zone categories explicitly non-buildable
_NON_BUILDABLE_CATEGORIES = {
    "ZP",   # Zeleň přírodního charakteru
    "ZS",   # Sídelní zeleň
    "NZ",   # Nezastavitelné území
    "ALE",  # Plochy lesní
    "AVO",  # Plochy vodní
    "DZ",   # Dopravní infrastruktura – železnice
    "DS",   # Dopravní plochy silniční
    "TI",   # Technická infrastruktura
    "PZE",  # Přírodní – zemědělská půda
}


def assess_buildability(
    parcel: Any | None,
    zoning_areas: list[Any],
    limits: list[Any],
) -> dict[str, Any]:
    """
    Assess buildability of a parcel based on zoning areas and planning limits.

    Returns dict with keys: is_buildable, rules_applied, explanation, confidence.
    """
    rules_applied: list[str] = []
    data_gaps: list[str] = []

    if parcel is None:
        data_gaps.append("parcel_not_found")
        return {
            "is_buildable": None,
            "rules_applied": rules_applied,
            "explanation": _INSUFFICIENT_DATA_EXPLANATION,
            "confidence": 0.0,
        }

    if not zoning_areas:
        data_gaps.append("no_zoning_data")
        return {
            "is_buildable": None,
            "rules_applied": rules_applied,
            "explanation": _INSUFFICIENT_DATA_EXPLANATION,
            "confidence": calculate_confidence_score(data_gaps),
        }

    # Check for critical planning limits that block construction
    critical_limits = [
        lim for lim in limits
        if (str(lim.severity.value) if hasattr(lim.severity, "value") else str(lim.severity)) == "CRITICAL"
    ]
    if critical_limits:
        names = [lim.limit_name or lim.limit_type or str(lim.id) for lim in critical_limits]
        rules_applied.append(f"CRITICAL planning limits present: {', '.join(names)}")
        return {
            "is_buildable": False,
            "rules_applied": rules_applied,
            "explanation": (
                f"Construction blocked by {len(critical_limits)} critical planning limit(s): "
                + "; ".join(names)
            ),
            "confidence": calculate_confidence_score(data_gaps),
        }

    # Determine buildability from zone categories
    buildable_votes = 0
    non_buildable_votes = 0
    for zone in zoning_areas:
        cat = zone.zone_category or ""
        cat_upper = cat.upper()
        if cat_upper in _BUILDABLE_CATEGORIES:
            buildable_votes += 1
            rules_applied.append(f"Zone {zone.zone_code or '?'} category '{cat}' is buildable")
        elif cat_upper in _NON_BUILDABLE_CATEGORIES:
            non_buildable_votes += 1
            rules_applied.append(f"Zone {zone.zone_code or '?'} category '{cat}' is non-buildable")
        else:
            data_gaps.append(f"unknown_zone_category:{cat}")
            rules_applied.append(f"Zone {zone.zone_code or '?'} category '{cat}' is unknown - cannot determine buildability")

    if non_buildable_votes > 0:
        is_buildable = False
        explanation = (
            f"Parcel is within non-buildable zone(s) ({non_buildable_votes} zone(s) restrict construction)."
        )
    elif buildable_votes > 0:
        is_buildable = True
        explanation = f"Parcel is within buildable zone(s) ({buildable_votes} zone(s) allow construction)."
    else:
        is_buildable = None
        data_gaps.append("no_recognized_zone_category")
        explanation = _INSUFFICIENT_DATA_EXPLANATION

    # Apply WARNING-level limit note
    warning_limits = [
        lim for lim in limits
        if (str(lim.severity.value) if hasattr(lim.severity, "value") else str(lim.severity)) == "WARNING"
    ]
    if warning_limits:
        names = [lim.limit_name or lim.limit_type or str(lim.id) for lim in warning_limits]
        rules_applied.append(f"WARNING planning limits present (review required): {', '.join(names)}")
        explanation += f" Note: {len(warning_limits)} warning-level limit(s) require review."

    return {
        "is_buildable": is_buildable,
        "rules_applied": rules_applied,
        "explanation": explanation,
        "confidence": calculate_confidence_score(data_gaps),
    }
