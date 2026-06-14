from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Company, Filing
from app.schemas import AnalyzeResponse, FilingCandidateResponse, FilingFetchResponse, FilingResponse
from app.services.filings import fetch_filing_by_accession, fetch_latest_filing, list_filing_candidates
from app.services.metrics import list_metrics_for_filing
from app.services.reports import create_report


router = APIRouter()


@router.get("", response_model=list[FilingResponse])
def list_filings(ticker: str | None = None, db: Session = Depends(get_db)) -> list[Filing]:
    query = select(Filing).order_by(Filing.created_at.desc())
    if ticker:
        query = query.join(Company).where(Company.ticker == ticker.upper())
    return list(db.scalars(query).all())


@router.post("/fetch", response_model=FilingFetchResponse)
async def fetch_filing(
    ticker: str = Query(..., min_length=1, max_length=16),
    form_types: list[str] = Query(default=["10-Q", "10-K"]),
    db: Session = Depends(get_db),
) -> FilingFetchResponse:
    normalized_forms = [item.upper() for item in form_types]
    try:
        company, filing, excerpt = await fetch_latest_filing(db, ticker, normalized_forms)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FilingFetchResponse(
        company=company,
        filing=filing,
        matched_form_types=normalized_forms,
        excerpt=excerpt,
        metrics=list_metrics_for_filing(db, filing.id),
    )


@router.get("/browse", response_model=list[FilingCandidateResponse])
async def browse_filings(
    ticker: str = Query(..., min_length=1, max_length=16),
    form_types: list[str] = Query(default=["10-Q", "10-K"]),
    limit: int = Query(default=12, ge=1, le=24),
    db: Session = Depends(get_db),
) -> list[dict]:
    normalized_forms = [item.upper() for item in form_types]
    try:
        _, candidates = await list_filing_candidates(db, ticker, normalized_forms, limit=limit)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return candidates


@router.post("/fetch-by-accession", response_model=FilingFetchResponse)
async def fetch_filing_by_history(
    ticker: str = Query(..., min_length=1, max_length=16),
    accession_number: str = Query(..., min_length=1),
    form_types: list[str] = Query(default=["10-Q", "10-K"]),
    db: Session = Depends(get_db),
) -> FilingFetchResponse:
    normalized_forms = [item.upper() for item in form_types]
    try:
        company, filing, excerpt = await fetch_filing_by_accession(db, ticker, accession_number, normalized_forms)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FilingFetchResponse(
        company=company,
        filing=filing,
        matched_form_types=normalized_forms,
        excerpt=excerpt,
        metrics=list_metrics_for_filing(db, filing.id),
    )


@router.post("/{filing_id}/analyze", response_model=AnalyzeResponse)
def analyze_filing(filing_id: int, db: Session = Depends(get_db)) -> AnalyzeResponse:
    try:
        report = create_report(db, filing_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return AnalyzeResponse(
        report_id=report.id,
        title=report.title,
        summary=report.summary,
        markdown=report.markdown,
        metrics=list_metrics_for_filing(db, filing_id),
    )
