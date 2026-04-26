from __future__ import annotations

import json
import pytest
from pathlib import Path


def test_geojson_importer_raises_on_missing_file():
    """ImportError must be raised for a non-existent file path, even with db=None."""
    from app.importers.geojson_importer import GeoJSONImporter
    importer = GeoJSONImporter(db=None)
    with pytest.raises(ImportError):
        importer.import_file("/nonexistent/path/file.geojson", source_id=None)


def test_geojson_importer_reads_fixture():
    """The test fixture GeoJSON should be parseable as a FeatureCollection."""
    fixture = Path(__file__).parent / "fixtures" / "test_parcel.geojson"
    assert fixture.exists(), f"Fixture file not found: {fixture}"
    data = json.loads(fixture.read_text())
    assert data["type"] == "FeatureCollection"
    assert len(data["features"]) > 0
    feat = data["features"][0]
    assert feat["geometry"]["type"] == "Polygon"
    assert "parcel_number" in feat["properties"]


def test_geojson_importer_dryrun_returns_feature_count():
    """With db=None, importer should parse features and return count without writing to DB."""
    from app.importers.geojson_importer import GeoJSONImporter
    fixture = Path(__file__).parent / "fixtures" / "test_parcel.geojson"
    importer = GeoJSONImporter(db=None)
    count = importer.import_file(str(fixture), source_id=None)
    assert count == 1


def test_zoning_fixture_is_valid():
    """The zoning test fixture should be valid GeoJSON with required properties."""
    fixture = Path(__file__).parent / "fixtures" / "test_zoning.geojson"
    assert fixture.exists(), f"Fixture file not found: {fixture}"
    data = json.loads(fixture.read_text())
    assert data["type"] == "FeatureCollection"
    assert len(data["features"]) > 0
    props = data["features"][0]["properties"]
    assert "zone_code" in props
    assert "_fixture_note" in props
