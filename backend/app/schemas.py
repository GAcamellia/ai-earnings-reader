from datetime import date, datetime

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app_name: str


class ReadyResponse(BaseModel):
    status: str
    app_name: str
    database: str


class CompanyCreate(BaseModel):
    ticker: str = Field(min_length=1, max_length=16)


class CompanyResponse(BaseModel):
    id: int
    ticker: str
    name: str
    cik: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class CatalogCompanyResponse(BaseModel):
    ticker: str
    name: str
    region: str
    market: str
    tag: str


class CatalogGroupResponse(BaseModel):
    slug: str
    title: str
    description: str
    availability: str
    companies: list[CatalogCompanyResponse]


class DiscoveryTopicResponse(BaseModel):
    slug: str
    title: str
    description: str
    query_hint: str
    availability: str
    company_count: int
    sample_tickers: list[str]


class CompanyDiscoveryResponse(BaseModel):
    ticker: str
    name: str
    availability: str
    region: str | None
    market: str | None
    tag: str | None
    group_title: str | None
    is_tracked: bool
    has_filings: bool
    has_reports: bool
    recommendation_reason: str | None = None


class CompanyOverviewResponse(BaseModel):
    ticker: str
    name: str
    cik: str | None
    is_tracked: bool
    availability: str
    region: str | None
    market: str | None
    tag: str | None
    group_title: str | None
    description: str
    filings: list["FilingResponse"]
    reports: list["ReportResponse"]
    latest_metrics: list["FinancialMetricResponse"]
    metric_trends: list["CompanyMetricTrendResponse"]
    related_companies: list[CatalogCompanyResponse]


class FilingResponse(BaseModel):
    id: int
    company_id: int
    form_type: str
    accession_number: str
    filing_date: date | None
    report_date: date | None
    primary_document: str
    filing_url: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class FilingCandidateResponse(BaseModel):
    accession_number: str
    form_type: str
    filing_date: date | None
    report_date: date | None
    primary_document: str
    filing_url: str
    is_imported: bool


class FinancialMetricResponse(BaseModel):
    id: int
    filing_id: int
    metric_name: str
    display_name: str
    value: str
    unit: str | None
    period_start: date | None
    period_end: date | None
    source: str

    model_config = {"from_attributes": True}


class CompanyMetricTrendResponse(BaseModel):
    metric_name: str
    display_name: str
    current_value: str
    previous_value: str | None
    change_label: str
    note: str


class FilingFetchResponse(BaseModel):
    company: CompanyResponse
    filing: FilingResponse
    matched_form_types: list[str]
    excerpt: str | None
    metrics: list[FinancialMetricResponse]


class AnalyzeResponse(BaseModel):
    report_id: int
    title: str
    summary: str
    markdown: str
    metrics: list[FinancialMetricResponse]


class ReportResponse(BaseModel):
    id: int
    filing_id: int
    title: str
    summary: str
    markdown: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ReaderCardResponse(BaseModel):
    title: str
    value: str
    note: str


class ReaderSignalResponse(BaseModel):
    label: str
    value: str
    tone: str
    note: str


class ReaderSourceContextResponse(BaseModel):
    company: str
    ticker: str
    form_type: str
    filing_date: date | None
    report_date: date | None
    filing_url: str
    metrics_count: int
    comparison_basis: str


class ReaderSectionResponse(BaseModel):
    title: str
    paragraphs: list[str]
    bullets: list[str]


class ReportReaderResponse(BaseModel):
    id: int
    filing_id: int
    title: str
    summary: str
    company_name: str
    ticker: str
    form_type: str
    filing_date: date | None
    report_date: date | None
    filing_url: str
    created_at: datetime
    cards: list[ReaderCardResponse]
    signals: list[ReaderSignalResponse]
    source_context: ReaderSourceContextResponse
    sections: list[ReaderSectionResponse]
    excerpt: str
