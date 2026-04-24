from __future__ import annotations

import pytest


def test_reproject_wgs84_to_sjtsk():
    """Reproject a Prague point from WGS84 (EPSG:4326) to S-JTSK (EPSG:5514)."""
    from app.gis.reprojection import reproject_geometry
    # A point in central Prague in WGS84
    wkt_wgs84 = "POINT(14.4212535 50.0874654)"
    result = reproject_geometry(wkt_wgs84, from_srid=4326, to_srid=5514)
    assert "POINT" in result
    from shapely import wkt
    pt = wkt.loads(result)
    # In EPSG:5514 (S-JTSK), Prague coordinates are roughly (-740000, -1044000)
    assert -800000 < pt.x < -700000, f"X coordinate out of expected range for Prague in S-JTSK: {pt.x}"
    assert -1100000 < pt.y < -990000, f"Y coordinate out of expected range for Prague in S-JTSK: {pt.y}"


def test_reproject_same_srid_returns_original():
    """Reprojection with same source and target SRID returns the original WKT."""
    from app.gis.reprojection import reproject_geometry
    wkt = "POINT(0 0)"
    result = reproject_geometry(wkt, from_srid=5514, to_srid=5514)
    assert result == wkt


def test_reproject_polygon():
    """Reprojection should work for Polygon geometries."""
    from app.gis.reprojection import reproject_geometry
    wkt_wgs84 = (
        "POLYGON((14.42 50.087, 14.421 50.087, 14.421 50.088, 14.42 50.088, 14.42 50.087))"
    )
    result = reproject_geometry(wkt_wgs84, from_srid=4326, to_srid=5514)
    assert "POLYGON" in result
    from shapely import wkt
    poly = wkt.loads(result)
    assert poly.is_valid


def test_aggregate_risk_severity_empty():
    """aggregate_risk_severity returns NONE when no limits are provided."""
    from app.gis.spatial_queries import aggregate_risk_severity
    result = aggregate_risk_severity([])
    assert result == "NONE"


def test_calculate_confidence_score_no_gaps():
    """calculate_confidence_score returns 1.0 when there are no data gaps."""
    from app.gis.spatial_queries import calculate_confidence_score
    assert calculate_confidence_score([]) == 1.0


def test_calculate_confidence_score_with_gaps():
    """calculate_confidence_score decreases with each data gap."""
    from app.gis.spatial_queries import calculate_confidence_score
    score = calculate_confidence_score(["gap1", "gap2"])
    assert 0.0 <= score < 1.0
