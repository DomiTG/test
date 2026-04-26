from __future__ import annotations

import pytest


def test_report_has_data_gaps_when_no_parcel():
    """Report must include data_gaps and found=False when parcel is None."""
    from app.report.engine import ReportEngine
    engine = ReportEngine(db=None)
    report = engine.build_report(
        report_id="test-123",
        input_address="Test Address 1, Praha",
        input_parcel_number=None,
        input_cadastral_area=None,
        parcel=None,
        buildings=[],
        units=[],
        cadastral_area=None,
        municipality=None,
        zoning_areas=[],
        limits=[],
    )
    assert len(report["data_gaps"]) > 0
    assert report["property_identification"]["found"] is False


def test_buildability_returns_none_without_zoning():
    """assess_buildability returns is_buildable=None and mentions insufficient data when no zoning."""
    from app.scoring.buildability import assess_buildability
    result = assess_buildability(parcel=None, zoning_areas=[], limits=[])
    assert result["is_buildable"] is None
    assert "Insufficient data" in result["explanation"]


def test_report_metadata_fields():
    """Report metadata must include required fields."""
    from app.report.engine import ReportEngine
    engine = ReportEngine(db=None)
    report = engine.build_report(
        report_id="meta-test-456",
        input_address="Somewhere",
        input_parcel_number="100/1",
        input_cadastral_area=None,
        parcel=None,
        buildings=[],
        units=[],
        cadastral_area=None,
        municipality=None,
        zoning_areas=[],
        limits=[],
    )
    assert report["report_metadata"]["report_id"] == "meta-test-456"
    assert "generated_at" in report["report_metadata"]
    assert report["report_metadata"]["version"] == "1.0"
    assert report["report_metadata"]["status"] in ("completed", "partial", "error")


def test_report_input_section():
    """Report input section should reflect the provided inputs."""
    from app.report.engine import ReportEngine
    engine = ReportEngine(db=None)
    report = engine.build_report(
        report_id="input-test",
        input_address="Václavské náměstí 1, Praha",
        input_parcel_number="123/4",
        input_cadastral_area="Nové Město",
        parcel=None,
        buildings=[],
        units=[],
        cadastral_area=None,
        municipality=None,
        zoning_areas=[],
        limits=[],
    )
    assert report["input"]["address"] == "Václavské náměstí 1, Praha"
    assert report["input"]["parcel_number"] == "123/4"
    assert report["input"]["cadastral_area"] == "Nové Město"


def test_report_buildability_assessment_present():
    """Report must always include buildability_assessment section."""
    from app.report.engine import ReportEngine
    engine = ReportEngine(db=None)
    report = engine.build_report(
        report_id="build-test",
        input_address=None,
        input_parcel_number=None,
        input_cadastral_area=None,
        parcel=None,
        buildings=[],
        units=[],
        cadastral_area=None,
        municipality=None,
        zoning_areas=[],
        limits=[],
    )
    ba = report["buildability_assessment"]
    assert "is_buildable" in ba
    assert "explanation" in ba
    assert "confidence" in ba


def test_report_ai_summary_placeholder():
    """AI summary section should indicate it is not available (no external AI configured)."""
    from app.report.engine import ReportEngine
    engine = ReportEngine(db=None)
    report = engine.build_report(
        report_id="ai-test",
        input_address=None,
        input_parcel_number=None,
        input_cadastral_area=None,
        parcel=None,
        buildings=[],
        units=[],
        cadastral_area=None,
        municipality=None,
        zoning_areas=[],
        limits=[],
    )
    assert report["ai_summary"]["placeholder"] is True
