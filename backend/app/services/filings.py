from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.company_catalog import find_catalog_company
from app.models import Company, Filing
from app.services.metrics import sync_filing_metrics
from app.services.sec_client import SecClient


async def ensure_company(db: Session, ticker: str) -> Company:
    catalog_company = find_catalog_company(ticker)
    if catalog_company and catalog_company["availability"] != "live":
        raise ValueError(
            f"{catalog_company['name']} ({catalog_company['ticker']}) is already in the recommendation catalog, "
            f"but this version does not yet support native filings from {catalog_company['market']}. "
            "For now, the live experience covers US-listed companies and China ADRs that file through the SEC."
        )

    company = db.scalar(select(Company).where(Company.ticker == ticker.upper()))
    if company:
        return company

    sec_client = SecClient()
    company_data = await sec_client.find_company(ticker)
    company = Company(
        ticker=company_data["ticker"],
        name=company_data["name"],
        cik=company_data["cik"],
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


async def fetch_latest_filing(db: Session, ticker: str, form_types: list[str]) -> tuple[Company, Filing, str | None]:
    company = await ensure_company(db, ticker)
    sec_client = SecClient()
    try:
        filing_data = await sec_client.get_latest_filing(company.cik, form_types)
    except ValueError:
        fallback_forms = [form for form in ["20-F", "6-K"] if form not in form_types]
        if not fallback_forms:
            raise
        filing_data = await sec_client.get_latest_filing(company.cik, form_types + fallback_forms)
    return await import_filing_record(db, company, filing_data)


async def fetch_filing_by_accession(
    db: Session,
    ticker: str,
    accession_number: str,
    form_types: list[str],
) -> tuple[Company, Filing, str | None]:
    company = await ensure_company(db, ticker)
    sec_client = SecClient()
    candidates = await sec_client.list_recent_filings(company.cik, form_types=form_types, limit=24)
    filing_data = next(
        (candidate for candidate in candidates if candidate["accession_number"] == accession_number),
        None,
    )
    if not filing_data:
        raise ValueError("The selected filing was not found in the recent SEC history for this company")
    return await import_filing_record(db, company, filing_data)


async def list_filing_candidates(
    db: Session,
    ticker: str,
    form_types: list[str],
    limit: int = 12,
) -> tuple[Company, list[dict]]:
    company = await ensure_company(db, ticker)
    sec_client = SecClient()
    candidates = await sec_client.list_recent_filings(company.cik, form_types=form_types, limit=limit)
    existing_accessions = {
        accession
        for accession in db.scalars(
            select(Filing.accession_number).where(Filing.company_id == company.id)
        ).all()
    }
    return company, [
        {
            **candidate,
            "is_imported": candidate["accession_number"] in existing_accessions,
        }
        for candidate in candidates
    ]


async def import_filing_record(
    db: Session,
    company: Company,
    filing_data: dict,
) -> tuple[Company, Filing, str | None]:
    sec_client = SecClient()
    existing = db.scalar(
        select(Filing).where(
            Filing.company_id == company.id,
            Filing.accession_number == filing_data["accession_number"],
        )
    )
    if existing:
        if not existing.metrics:
            try:
                companyfacts = await sec_client.get_companyfacts(company.cik)
                sync_filing_metrics(db, existing, companyfacts)
            except Exception:
                pass
        excerpt = existing.filing_text[:600] if existing.filing_text else None
        return company, existing, excerpt

    filing_text = await sec_client.download_filing_text(filing_data["filing_url"])
    filing = Filing(
        company_id=company.id,
        form_type=filing_data["form_type"],
        accession_number=filing_data["accession_number"],
        filing_date=filing_data["filing_date"],
        report_date=filing_data["report_date"],
        primary_document=filing_data["primary_document"],
        filing_url=filing_data["filing_url"],
        status="downloaded",
        filing_text=filing_text,
    )
    db.add(filing)
    db.commit()
    db.refresh(filing)
    try:
        companyfacts = await sec_client.get_companyfacts(company.cik)
        sync_filing_metrics(db, filing, companyfacts)
    except Exception:
        pass
    excerpt = filing_text[:600] if filing_text else None
    return company, filing, excerpt
