from __future__ import annotations

import uuid
from sqlalchemy.orm import Session
from app.models.report import Report, ReportStatus
from app.services.parcel_service import get_parcel_with_context
from app.gis.spatial_queries import get_zoning_for_parcel, get_limits_for_parcel
from app.report.engine import ReportEngine
from app.core.logging import get_logger

logger = get_logger(__name__)


def create_report(
    db: Session,
    input_address: str | None,
    input_parcel_number: str | None,
    input_cadastral_area: str | None,
) -> Report:
    """Create a new report record and immediately generate its content."""
    report = Report(
        id=uuid.uuid4(),
        input_address=input_address,
        input_parcel_number=input_parcel_number,
        input_cadastral_area=input_cadastral_area,
        status=ReportStatus.PROCESSING,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    try:
        _generate_report_content(db, report)
    except Exception as exc:
        logger.exception("Report generation failed for %s: %s", report.id, exc)
        report.status = ReportStatus.ERROR
        report.error_message = str(exc)
        db.commit()

    return report


def _generate_report_content(db: Session, report: Report) -> None:
    """Resolve parcel, build report JSON, and update report record."""
    parcel = None
    buildings = []
    units = []
    cadastral_area = None
    municipality = None
    zoning_areas = []
    limits = []

    # Try to find parcel by parcel_number + cadastral_area
    if report.input_parcel_number:
        from sqlalchemy import select
        from app.models.parcel import Parcel
        from app.models.cadastral_area import CadastralArea
        stmt = select(Parcel)
        if report.input_cadastral_area:
            stmt = (
                stmt.join(CadastralArea, Parcel.cadastral_area_id == CadastralArea.id)
                .where(
                    Parcel.parcel_number == report.input_parcel_number,
                    CadastralArea.name.ilike(f"%{report.input_cadastral_area}%"),
                )
            )
        else:
            stmt = stmt.where(Parcel.parcel_number == report.input_parcel_number)
        parcel = db.scalars(stmt).first()

    if parcel:
        ctx = get_parcel_with_context(db, str(parcel.id))
        parcel = ctx["parcel"]
        buildings = ctx["buildings"]
        units = ctx["units"]
        cadastral_area = ctx["cadastral_area"]
        municipality = ctx["municipality"]
        zoning_areas = get_zoning_for_parcel(db, str(parcel.id))
        limits = get_limits_for_parcel(db, str(parcel.id))
        report.parcel_id = parcel.id

    engine = ReportEngine(db=db)
    report_json = engine.build_report(
        report_id=str(report.id),
        input_address=report.input_address,
        input_parcel_number=report.input_parcel_number,
        input_cadastral_area=report.input_cadastral_area,
        parcel=parcel,
        buildings=buildings,
        units=units,
        cadastral_area=cadastral_area,
        municipality=municipality,
        zoning_areas=zoning_areas,
        limits=limits,
    )

    report.report_json = report_json
    # Report is COMPLETED once the engine finishes, regardless of data gaps (partial data is still a completed run)
    report.status = ReportStatus.COMPLETED
    db.commit()
    db.refresh(report)
