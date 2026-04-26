from __future__ import annotations

from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.report import Report, ReportStatus
from app.schemas.report import ReportCreateRequest, ReportResponse, ReportDetailResponse
from app.services.report_service import create_report

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("/", response_model=ReportResponse, status_code=201)
def create_report_endpoint(payload: ReportCreateRequest, db: Session = Depends(get_db)):
    """Create a due-diligence report for a parcel."""
    if not payload.input_address and not payload.input_parcel_number:
        raise HTTPException(status_code=422, detail="Provide at least input_address or input_parcel_number")
    report = create_report(
        db,
        input_address=payload.input_address,
        input_parcel_number=payload.input_parcel_number,
        input_cadastral_area=payload.input_cadastral_area,
    )
    return report


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(report_id: UUID, db: Session = Depends(get_db)):
    """Get report status and metadata."""
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    return report


@router.get("/{report_id}/json", response_model=ReportDetailResponse)
def get_report_json(report_id: UUID, db: Session = Depends(get_db)):
    """Download the full report JSON."""
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    if report.status not in (ReportStatus.COMPLETED,):
        raise HTTPException(status_code=409, detail=f"Report is not yet completed (status: {report.status})")
    return report


@router.get("/{report_id}/pdf")
def get_report_pdf(report_id: UUID, db: Session = Depends(get_db)):
    """Download the report as a PDF file."""
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    if report.status != ReportStatus.COMPLETED or report.report_json is None:
        raise HTTPException(
            status_code=409,
            detail="PDF generation requires a completed report with JSON data",
        )
    from app.report.pdf_generator import generate_pdf
    pdf_bytes = generate_pdf(report.report_json)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report-{report_id}.pdf"},
    )
