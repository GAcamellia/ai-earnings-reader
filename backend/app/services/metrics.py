from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import Filing, FinancialMetric


@dataclass(frozen=True)
class MetricDefinition:
    metric_name: str
    display_name: str
    taxonomy: str
    concepts: tuple[str, ...]
    preferred_units: tuple[str, ...]


METRIC_DEFINITIONS: tuple[MetricDefinition, ...] = (
    MetricDefinition(
        metric_name="revenue",
        display_name="Revenue",
        taxonomy="us-gaap",
        concepts=(
            "RevenueFromContractWithCustomerExcludingAssessedTax",
            "SalesRevenueNet",
            "Revenues",
        ),
        preferred_units=("USD",),
    ),
    MetricDefinition(
        metric_name="net_income",
        display_name="Net income",
        taxonomy="us-gaap",
        concepts=("NetIncomeLoss",),
        preferred_units=("USD",),
    ),
    MetricDefinition(
        metric_name="operating_income",
        display_name="Operating income",
        taxonomy="us-gaap",
        concepts=("OperatingIncomeLoss",),
        preferred_units=("USD",),
    ),
    MetricDefinition(
        metric_name="cash",
        display_name="Cash and equivalents",
        taxonomy="us-gaap",
        concepts=("CashAndCashEquivalentsAtCarryingValue",),
        preferred_units=("USD",),
    ),
    MetricDefinition(
        metric_name="eps_basic",
        display_name="EPS",
        taxonomy="us-gaap",
        concepts=("EarningsPerShareBasic",),
        preferred_units=("USD/shares", "USD / shares"),
    ),
)


def sync_filing_metrics(db: Session, filing: Filing, companyfacts: dict[str, Any]) -> list[FinancialMetric]:
    db.execute(delete(FinancialMetric).where(FinancialMetric.filing_id == filing.id))
    metrics: list[FinancialMetric] = []

    for definition in METRIC_DEFINITIONS:
        match = extract_metric(companyfacts, definition, filing.report_date, filing.filing_date)
        if not match:
            continue

        metric = FinancialMetric(
            filing_id=filing.id,
            metric_name=definition.metric_name,
            display_name=definition.display_name,
            value=format_metric_value(match["val"], definition.metric_name),
            unit=match.get("unit"),
            period_start=parse_optional_date(match.get("start")),
            period_end=parse_optional_date(match.get("end")),
            source=f"{definition.taxonomy}:{match['concept']}",
        )
        db.add(metric)
        metrics.append(metric)

    db.commit()
    for metric in metrics:
        db.refresh(metric)
    return metrics


def extract_metric(
    companyfacts: dict[str, Any],
    definition: MetricDefinition,
    report_date: date | None,
    filing_date: date | None,
) -> dict[str, Any] | None:
    facts = companyfacts.get("facts", {}).get(definition.taxonomy, {})
    best_entry: dict[str, Any] | None = None
    best_score: tuple[int, int, int] | None = None

    for concept in definition.concepts:
        concept_payload = facts.get(concept)
        if not concept_payload:
            continue
        for unit_name in definition.preferred_units:
            for entry in concept_payload.get("units", {}).get(unit_name, []):
                if "val" not in entry or "end" not in entry:
                    continue
                score = score_metric_entry(entry, report_date, filing_date)
                if best_score is None or score < best_score:
                    best_entry = dict(entry)
                    best_entry["concept"] = concept
                    best_entry["unit"] = unit_name
                    best_score = score

    return best_entry


def score_metric_entry(
    entry: dict[str, Any],
    report_date: date | None,
    filing_date: date | None,
) -> tuple[int, int, int]:
    end_date = parse_optional_date(entry.get("end"))
    filed_date = parse_optional_date(entry.get("filed"))
    exact_end_match = 0 if report_date and end_date == report_date else 1
    end_distance = abs((report_date - end_date).days) if report_date and end_date else 9999
    filing_distance = abs((filing_date - filed_date).days) if filing_date and filed_date else 9999
    return (exact_end_match, end_distance, filing_distance)


def parse_optional_date(value: Any) -> date | None:
    if not value or not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def format_metric_value(raw_value: Any, metric_name: str) -> str:
    if isinstance(raw_value, (int, float)):
        if metric_name == "eps_basic":
            return f"{raw_value:.2f}"
        abs_value = abs(raw_value)
        if abs_value >= 1_000_000_000:
            return f"{raw_value / 1_000_000_000:.2f}B"
        if abs_value >= 1_000_000:
            return f"{raw_value / 1_000_000:.2f}M"
        return f"{raw_value:,.0f}"
    return str(raw_value)


def list_metrics_for_filing(db: Session, filing_id: int) -> list[FinancialMetric]:
    return list(
        db.scalars(
            select(FinancialMetric)
            .where(FinancialMetric.filing_id == filing_id)
            .order_by(FinancialMetric.display_name)
        ).all()
    )
