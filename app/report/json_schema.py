from __future__ import annotations

REPORT_JSON_SCHEMA: dict = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "DueDiligenceReport",
    "type": "object",
    "required": ["report_metadata", "input", "property_identification", "data_gaps"],
    "properties": {
        "report_metadata": {
            "type": "object",
            "properties": {
                "report_id": {"type": "string"},
                "generated_at": {"type": "string", "format": "date-time"},
                "version": {"type": "string"},
                "status": {"type": "string", "enum": ["completed", "partial", "error"]},
            },
        },
        "input": {
            "type": "object",
            "properties": {
                "address": {"type": ["string", "null"]},
                "parcel_number": {"type": ["string", "null"]},
                "cadastral_area": {"type": ["string", "null"]},
            },
        },
        "property_identification": {
            "type": "object",
            "properties": {
                "found": {"type": "boolean"},
                "parcel_id": {"type": ["string", "null"]},
                "parcel_number": {"type": ["string", "null"]},
                "cadastral_area": {"type": ["string", "null"]},
                "note": {"type": ["string", "null"]},
            },
        },
        "data_gaps": {"type": "array", "items": {"type": "string"}},
    },
}
