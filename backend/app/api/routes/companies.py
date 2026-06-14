from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.company_catalog import find_catalog_company, get_company_catalog, get_discovery_topics
from app.db import get_db
from app.models import Company, Filing, FinancialMetric, Report
from app.schemas import (
    CatalogGroupResponse,
    CompanyCreate,
    CompanyDiscoveryResponse,
    DiscoveryTopicResponse,
    CompanyMetricTrendResponse,
    CompanyOverviewResponse,
    CompanyResponse,
)
from app.services.filings import ensure_company


router = APIRouter()


@router.get("", response_model=list[CompanyResponse])
def list_companies(db: Session = Depends(get_db)) -> list[Company]:
    return list(db.scalars(select(Company).order_by(Company.ticker)).all())


@router.get("/catalog", response_model=list[CatalogGroupResponse])
def company_catalog() -> list[dict]:
    return get_company_catalog()


@router.get("/topics", response_model=list[DiscoveryTopicResponse])
def company_topics() -> list[dict]:
    return get_discovery_topics()


@router.get("/discover", response_model=list[CompanyDiscoveryResponse])
def discover_companies(
    q: str = "",
    availability: str | None = Query(default=None),
    group: str | None = Query(default=None),
    topic: str | None = Query(default=None),
    limit: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[CompanyDiscoveryResponse]:
    query = q.strip().lower()
    topic_slug = topic.strip().lower() if topic else None
    tracked_companies = {
        company.ticker.upper(): company
        for company in db.scalars(select(Company).order_by(Company.ticker)).all()
    }
    tracked_meta = {
        company.ticker.upper(): {
            "has_filings": bool(company.filings),
            "has_reports": any(filing.reports for filing in company.filings),
        }
        for company in tracked_companies.values()
    }

    results: list[CompanyDiscoveryResponse] = []
    seen: set[str] = set()

    for catalog_group in get_company_catalog():
        if group and catalog_group["slug"] != group:
            continue
        if availability and catalog_group["availability"] != availability:
            continue

        for catalog_company in catalog_group["companies"]:
            ticker = catalog_company["ticker"].upper()
            if topic_slug and topic_slug not in [entry.lower() for entry in catalog_company.get("topics", [])]:
                continue
            haystack = " ".join(
                [
                    ticker,
                    catalog_company["name"],
                    catalog_company["region"],
                    catalog_company["market"],
                    catalog_company["tag"],
                    catalog_group["title"],
                    " ".join(catalog_company.get("topics", [])),
                ]
            ).lower()
            if query and query not in haystack:
                continue
            company = tracked_companies.get(ticker)
            meta = tracked_meta.get(ticker, {"has_filings": False, "has_reports": False})
            results.append(
                CompanyDiscoveryResponse(
                    ticker=ticker,
                    name=company.name if company else catalog_company["name"],
                    availability=catalog_group["availability"],
                    region=catalog_company["region"],
                    market=catalog_company["market"],
                    tag=catalog_company["tag"],
                    group_title=catalog_group["title"],
                    is_tracked=company is not None,
                    has_filings=meta["has_filings"],
                    has_reports=meta["has_reports"],
                    recommendation_reason=build_discovery_reason(
                        query=query,
                        ticker=ticker,
                        name=company.name if company else catalog_company["name"],
                        region=catalog_company["region"],
                        market=catalog_company["market"],
                        tag=catalog_company["tag"],
                        group_title=catalog_group["title"],
                        availability=catalog_group["availability"],
                        is_tracked=company is not None,
                        has_filings=meta["has_filings"],
                        has_reports=meta["has_reports"],
                    ),
                )
            )
            seen.add(ticker)

    if not group and not topic_slug:
        for ticker, company in tracked_companies.items():
            if ticker in seen:
                continue
            haystack = f"{ticker} {company.name}".lower()
            if query and query not in haystack:
                continue
            meta = tracked_meta.get(ticker, {"has_filings": False, "has_reports": False})
            results.append(
                CompanyDiscoveryResponse(
                    ticker=ticker,
                    name=company.name,
                    availability="live",
                    region=None,
                    market=None,
                    tag=None,
                    group_title="Tracked companies",
                    is_tracked=True,
                    has_filings=meta["has_filings"],
                    has_reports=meta["has_reports"],
                    recommendation_reason=build_discovery_reason(
                        query=query,
                        ticker=ticker,
                        name=company.name,
                        region=None,
                        market=None,
                        tag=None,
                        group_title="Tracked companies",
                        availability="live",
                        is_tracked=True,
                        has_filings=meta["has_filings"],
                        has_reports=meta["has_reports"],
                    ),
                )
            )

    results.sort(key=lambda item: discovery_sort_key(item, query))
    return results[:limit]


@router.get("/{ticker}/overview", response_model=CompanyOverviewResponse)
def company_overview(ticker: str, db: Session = Depends(get_db)) -> CompanyOverviewResponse:
    normalized = ticker.strip().upper()
    company = db.scalar(select(Company).where(Company.ticker == normalized))
    catalog_company = find_catalog_company(normalized)

    if not company and not catalog_company:
        raise HTTPException(status_code=404, detail="Company not found")

    filings: list[Filing] = []
    reports: list[Report] = []
    latest_metrics = []
    metric_trends: list[CompanyMetricTrendResponse] = []

    if company:
        all_filings = list(
            db.scalars(
                select(Filing)
                .where(Filing.company_id == company.id)
                .order_by(Filing.filing_date.desc(), Filing.created_at.desc())
            ).all()
        )
        filings = all_filings[:5]
        reports = list(
            db.scalars(
                select(Report)
                .join(Filing, Report.filing_id == Filing.id)
                .where(Filing.company_id == company.id)
                .order_by(Report.created_at.desc())
                .limit(5)
            ).all()
        )
        latest_metrics = list(filings[0].metrics) if filings and filings[0].metrics else []
        metric_trends = build_metric_trends(all_filings)

    related_companies = []
    if catalog_company:
        for group in get_company_catalog():
            if group["slug"] != catalog_company["group_slug"]:
                continue
            related_companies = [
                item
                for item in group["companies"]
                if item["ticker"].upper() != normalized
            ][:4]
            break

    name = catalog_company["name"] if catalog_company else company.name
    availability = catalog_company["availability"] if catalog_company else "live"
    region = catalog_company["region"] if catalog_company else None
    market = catalog_company["market"] if catalog_company else None
    tag = catalog_company["tag"] if catalog_company else None
    group_title = catalog_company["group_title"] if catalog_company else None
    description = build_company_description(
        name=name,
        availability=availability,
        region=region,
        market=market,
        tag=tag,
        filings_count=len(filings),
        reports_count=len(reports),
    )

    return CompanyOverviewResponse(
        ticker=normalized,
        name=name,
        cik=company.cik if company else None,
        is_tracked=company is not None,
        availability=availability,
        region=region,
        market=market,
        tag=tag,
        group_title=group_title,
        description=description,
        filings=filings,
        reports=reports,
        latest_metrics=latest_metrics,
        metric_trends=metric_trends,
        related_companies=related_companies,
    )


@router.post("/watchlist", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def add_company(payload: CompanyCreate, db: Session = Depends(get_db)) -> Company:
    try:
        return await ensure_company(db, payload.ticker)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def build_company_description(
    *,
    name: str,
    availability: str,
    region: str | None,
    market: str | None,
    tag: str | None,
    filings_count: int,
    reports_count: int,
) -> str:
    if availability != "live":
        return (
            f"{name} is already in the recommendation catalog under {region or 'its market'} listings. "
            f"Native filing support for {market or 'this market'} is planned next, so this page currently acts as a discovery entry point."
        )
    if filings_count or reports_count:
        return (
            f"{name} is available in the live product today. Use this page to move from company context into the latest filings, "
            "generated briefs, and quick metric snapshots."
        )
    if region and tag:
        return (
            f"{name} is part of the curated catalog for {region}. It is tagged under {tag.lower()}, "
            "so this is a good place to start before fetching the first filing."
        )
    return f"{name} is available in the catalog and ready to become a company landing page inside the product."


def build_metric_trends(all_filings: list[Filing]) -> list[CompanyMetricTrendResponse]:
    if not all_filings:
        return []

    latest_filing = all_filings[0]
    previous_filing = next(
        (
            filing
            for filing in all_filings[1:]
            if filing.form_type == latest_filing.form_type and filing.metrics
        ),
        None,
    )
    latest_metrics = {metric.metric_name: metric for metric in latest_filing.metrics}
    previous_metrics = {metric.metric_name: metric for metric in previous_filing.metrics} if previous_filing else {}

    ordered_names = ["revenue", "net_income", "operating_income", "cash", "eps_basic"]
    trends: list[CompanyMetricTrendResponse] = []
    for metric_name in ordered_names:
        current = latest_metrics.get(metric_name)
        if not current:
            continue
        previous = previous_metrics.get(metric_name)
        trends.append(
            CompanyMetricTrendResponse(
                metric_name=metric_name,
                display_name=current.display_name,
                current_value=current.value,
                previous_value=previous.value if previous else None,
                change_label=build_change_label(current, previous),
                note=build_trend_note(current, previous, latest_filing.form_type),
            )
        )
    return trends


def build_change_label(current: FinancialMetric, previous: FinancialMetric | None) -> str:
    if not previous:
        return "First tracked period"

    current_number = parse_metric_number(current.value)
    previous_number = parse_metric_number(previous.value)
    if current_number is None or previous_number is None:
        return f"Prior comparable filing: {previous.value}"
    if previous_number == 0:
        return "Prior period was zero"

    change_pct = ((current_number - previous_number) / abs(previous_number)) * 100
    direction = "up" if change_pct > 0 else "down" if change_pct < 0 else "flat"
    return f"{direction} {abs(change_pct):.1f}% vs prior comparable filing"


def build_trend_note(current: FinancialMetric, previous: FinancialMetric | None, form_type: str) -> str:
    if not previous:
        return f"This is the first {form_type} in the local comparison set for {current.display_name.lower()}."

    current_number = parse_metric_number(current.value)
    previous_number = parse_metric_number(previous.value)
    if current_number is None or previous_number is None:
        return f"Current value {current.value}; prior comparable filing {previous.value}."

    if current_number > previous_number:
        return f"{current.display_name} is running ahead of the prior comparable {form_type}."
    if current_number < previous_number:
        return f"{current.display_name} is softer than the prior comparable {form_type}."
    return f"{current.display_name} is broadly unchanged versus the prior comparable {form_type}."


def parse_metric_number(value: str) -> float | None:
    text = value.strip().upper().replace(",", "")
    multiplier = 1.0
    if text.endswith("B"):
        multiplier = 1_000_000_000
        text = text[:-1]
    elif text.endswith("M"):
        multiplier = 1_000_000
        text = text[:-1]

    try:
        return float(text) * multiplier
    except ValueError:
        return None


def discovery_sort_key(item: CompanyDiscoveryResponse, query: str) -> tuple:
    return (
        -discovery_match_score(item, query),
        0 if item.availability == "live" else 1,
        0 if item.has_reports else 1,
        0 if item.has_filings else 1,
        0 if item.is_tracked else 1,
        item.name.lower(),
        item.ticker.lower(),
    )


def discovery_match_score(item: CompanyDiscoveryResponse, query: str) -> int:
    score = 0
    normalized_query = query.strip().lower()
    ticker = item.ticker.lower()
    name = item.name.lower()
    region = (item.region or "").lower()
    market = (item.market or "").lower()
    tag = (item.tag or "").lower()
    group_title = (item.group_title or "").lower()

    if not normalized_query:
        score += 18 if item.has_reports else 0
        score += 10 if item.has_filings else 0
        score += 6 if item.is_tracked else 0
        score += 8 if item.availability == "live" else 0
        return score

    if ticker == normalized_query:
        score += 120
    elif ticker.startswith(normalized_query):
        score += 80
    elif normalized_query in ticker:
        score += 55

    if name == normalized_query:
        score += 100
    elif name.startswith(normalized_query):
        score += 70
    elif normalized_query in name:
        score += 45

    if normalized_query in tag:
        score += 28
    if normalized_query in group_title:
        score += 20
    if normalized_query in region:
        score += 16
    if normalized_query in market:
        score += 14

    if item.has_reports:
        score += 36
    elif item.has_filings:
        score += 20
    if item.availability == "live":
        score += 18
    if item.is_tracked:
        score += 10
    return score


def build_discovery_reason(
    *,
    query: str,
    ticker: str,
    name: str,
    region: str | None,
    market: str | None,
    tag: str | None,
    group_title: str | None,
    availability: str,
    is_tracked: bool,
    has_filings: bool,
    has_reports: bool,
) -> str:
    normalized_query = query.strip().lower()
    name_lower = name.lower()
    ticker_lower = ticker.lower()
    tag_lower = (tag or "").lower()
    region_lower = (region or "").lower()
    market_lower = (market or "").lower()
    group_lower = (group_title or "").lower()

    if has_reports:
        return "A readable brief already exists, so this is one of the fastest companies to open."
    if has_filings:
        return "Filing data is already stored, so the next step is generating or reopening the brief."
    if normalized_query:
        if normalized_query == ticker_lower or normalized_query in ticker_lower:
            return f"Strong ticker match for {ticker}."
        if normalized_query in name_lower:
            return f"Strong company-name match for {name}."
        if normalized_query in tag_lower:
            return f"Matched the theme '{tag}'."
        if normalized_query in region_lower:
            return f"Matched the region '{region}'."
        if normalized_query in market_lower:
            return f"Matched the market '{market}'."
        if normalized_query in group_lower:
            return f"Matched the curated group '{group_title}'."
    if availability == "live" and is_tracked:
        return "Already in your live workspace coverage."
    if availability == "live":
        return "Live filing workflow is available for this company."
    return "Included in discovery now, with deeper market support planned next."
