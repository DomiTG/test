from __future__ import annotations

import io
from typing import Any
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from app.core.logging import get_logger

logger = get_logger(__name__)


def generate_pdf(report_json: dict[str, Any]) -> bytes:
    """Generate a PDF due-diligence report from report_json. Returns PDF bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    heading_style = styles["Heading2"]
    normal_style = styles["Normal"]
    small_style = ParagraphStyle("small", parent=normal_style, fontSize=8)

    story = []

    # Title
    meta = report_json.get("report_metadata", {})
    story.append(Paragraph("Due-Diligence Report — Czech Republic", title_style))
    story.append(Paragraph(f"Report ID: {meta.get('report_id', 'N/A')}", normal_style))
    story.append(Paragraph(f"Generated: {meta.get('generated_at', 'N/A')}", normal_style))
    story.append(Paragraph(f"Status: {meta.get('status', 'N/A').upper()}", normal_style))
    story.append(Spacer(1, 0.5 * cm))

    # Input
    inp = report_json.get("input", {})
    story.append(Paragraph("1. Input", heading_style))
    story.append(Paragraph(f"Address: {inp.get('address') or 'N/A'}", normal_style))
    story.append(Paragraph(f"Parcel number: {inp.get('parcel_number') or 'N/A'}", normal_style))
    story.append(Paragraph(f"Cadastral area: {inp.get('cadastral_area') or 'N/A'}", normal_style))
    story.append(Spacer(1, 0.3 * cm))

    # Property identification
    prop_id = report_json.get("property_identification", {})
    story.append(Paragraph("2. Property Identification", heading_style))
    story.append(Paragraph(f"Found: {prop_id.get('found')}", normal_style))
    if prop_id.get("note"):
        story.append(Paragraph(f"Note: {prop_id['note']}", normal_style))
    story.append(Spacer(1, 0.3 * cm))

    # Parcel
    parcel = report_json.get("parcel", {})
    story.append(Paragraph("3. Parcel Details", heading_style))
    if parcel:
        story.append(Paragraph(f"Parcel number: {parcel.get('parcel_number') or 'N/A'}", normal_style))
        story.append(Paragraph(f"Area (m²): {parcel.get('area_m2') or 'N/A'}", normal_style))
        story.append(Paragraph(f"Land use: {parcel.get('land_use') or 'N/A'}", normal_style))
    else:
        story.append(Paragraph("No parcel data available.", normal_style))
    story.append(Spacer(1, 0.3 * cm))

    # Zoning
    zoning = report_json.get("zoning", {})
    story.append(Paragraph("4. Zoning", heading_style))
    zones = zoning.get("zones", [])
    if zones:
        table_data = [["Zone code", "Zone name", "Category"]]
        for z in zones[:20]:
            table_data.append([
                z.get("zone_code") or "",
                z.get("zone_name") or "",
                z.get("zone_category") or "",
            ])
        t = Table(table_data, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
        ]))
        story.append(t)
    else:
        story.append(Paragraph("No zoning data available.", normal_style))
    story.append(Spacer(1, 0.3 * cm))

    # Territorial limits
    lims = report_json.get("territorial_limits", {})
    story.append(Paragraph("5. Territorial Limits", heading_style))
    story.append(Paragraph(f"Maximum severity: {lims.get('max_severity', 'NONE')}", normal_style))
    lim_list = lims.get("limits", [])
    if lim_list:
        for lim in lim_list[:20]:
            story.append(Paragraph(
                f"[{lim.get('severity')}] {lim.get('limit_name') or lim.get('limit_type') or 'N/A'}: {lim.get('description') or ''}",
                small_style,
            ))
    else:
        story.append(Paragraph("No planning limits found.", normal_style))
    story.append(Spacer(1, 0.3 * cm))

    # Buildability
    build = report_json.get("buildability_assessment", {})
    story.append(Paragraph("6. Buildability Assessment", heading_style))
    story.append(Paragraph(f"Buildable: {build.get('is_buildable')}", normal_style))
    story.append(Paragraph(f"Confidence: {build.get('confidence', 0.0)}", normal_style))
    story.append(Paragraph(f"Explanation: {build.get('explanation', '')}", normal_style))
    story.append(Spacer(1, 0.3 * cm))

    # Data gaps
    gaps = report_json.get("data_gaps", [])
    story.append(Paragraph("7. Data Gaps", heading_style))
    if gaps:
        for gap in gaps:
            story.append(Paragraph(f"• {gap}", normal_style))
    else:
        story.append(Paragraph("No data gaps detected.", normal_style))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    logger.info("Generated PDF report, size=%d bytes", len(pdf_bytes))
    return pdf_bytes
