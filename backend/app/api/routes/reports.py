from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Report
from app.schemas import ReportReaderResponse, ReportResponse
from app.services.reports import build_report_reader_data


router = APIRouter()


@router.get("", response_model=list[ReportResponse])
def list_reports(db: Session = Depends(get_db)) -> list[Report]:
    return list(db.scalars(select(Report).order_by(Report.created_at.desc())).all())


@router.get("/{report_id}/reader", response_model=ReportReaderResponse)
def get_report_reader(report_id: int, db: Session = Depends(get_db)) -> ReportReaderResponse:
    report = db.scalar(select(Report).where(Report.id == report_id))
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return ReportReaderResponse(**build_report_reader_data(report))


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(report_id: int, db: Session = Depends(get_db)) -> Report:
    report = db.scalar(select(Report).where(Report.id == report_id))
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
