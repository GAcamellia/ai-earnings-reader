from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Filing, FinancialMetric, Report


METRIC_PRIORITY = ["revenue", "net_income", "operating_income", "cash", "eps_basic"]


def build_report_markdown(
    filing: Filing,
    metrics: list[FinancialMetric],
    previous_metrics: list[FinancialMetric],
) -> tuple[str, str]:
    excerpt = build_excerpt(filing.filing_text)
    period = filing.report_date.isoformat() if filing.report_date else "Not disclosed"
    metrics_map = {metric.metric_name: metric for metric in metrics}
    previous_map = {metric.metric_name: metric for metric in previous_metrics}
    revenue = metrics_map.get("revenue")
    net_income = metrics_map.get("net_income")
    summary = build_summary_line(filing, metrics_map, previous_map)
    metric_lines = build_metric_lines(metrics_map, previous_map)
    highlight_lines = build_highlight_lines(metrics_map, previous_map)
    interpretation_lines = build_interpretation_lines(metrics_map, previous_map)
    risk_lines = build_risk_lines(filing, metrics_map, previous_map)
    markdown = f"""# {filing.company.name} {filing.form_type} Earnings Brief

## Bottom Line
{summary}

## Filing Snapshot
- Company: {filing.company.ticker} / {filing.company.name}
- Form type: {filing.form_type}
- Filing date: {filing.filing_date.isoformat() if filing.filing_date else "Not disclosed"}
- Reporting period: {period}
- Source filing: {filing.filing_url}

## What Matters First
{highlight_lines}

## Key Numbers
{metric_lines}

## How To Read It
{interpretation_lines}

## What To Watch
{risk_lines}

## Source Excerpt
{excerpt or "A clean excerpt was not available from the filing text."}

## Note
This version prioritizes low-cost analysis by using SEC companyfacts and filing text directly, without relying on paid model-heavy workflows.

## Disclaimer
For research purposes only. This is not investment advice.
"""
    return summary, markdown


def create_report(db: Session, filing_id: int) -> Report:
    filing = db.scalar(select(Filing).where(Filing.id == filing_id))
    if not filing:
        raise ValueError("Filing not found")

    metrics = list(filing.metrics)
    previous_filing = db.scalar(
        select(Filing)
        .where(
            Filing.company_id == filing.company_id,
            Filing.form_type == filing.form_type,
            Filing.id != filing.id,
        )
        .order_by(Filing.filing_date.desc(), Filing.created_at.desc())
    )
    previous_metrics = list(previous_filing.metrics) if previous_filing else []

    existing_report = db.scalar(
        select(Report)
        .where(Report.filing_id == filing_id)
        .order_by(Report.created_at.desc())
    )
    if existing_report:
        summary, markdown = build_report_markdown(filing, metrics, previous_metrics)
        existing_report.summary = summary
        existing_report.markdown = markdown
        filing.status = "analyzed"
        db.commit()
        db.refresh(existing_report)
        return existing_report

    summary, markdown = build_report_markdown(filing, metrics, previous_metrics)
    report = Report(
        filing_id=filing.id,
        title=f"{filing.company.ticker} {filing.form_type} Earnings Brief",
        summary=summary,
        markdown=markdown,
    )
    filing.status = "analyzed"
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def build_report_reader_data(report: Report) -> dict:
    filing = report.filing
    metrics = list(filing.metrics)
    metrics_map = {metric.metric_name: metric for metric in metrics}
    previous_map = build_previous_metrics_map(filing)
    live_summary = build_summary_line(filing, metrics_map, previous_map)

    return {
        "id": report.id,
        "filing_id": report.filing_id,
        "title": report.title,
        "summary": live_summary,
        "company_name": filing.company.name,
        "ticker": filing.company.ticker,
        "form_type": filing.form_type,
        "filing_date": filing.filing_date,
        "report_date": filing.report_date,
        "filing_url": filing.filing_url,
        "created_at": report.created_at,
        "cards": build_reader_cards(filing, metrics_map),
        "signals": build_reader_signals(filing, metrics_map, previous_map),
        "source_context": build_source_context(filing, metrics, previous_map),
        "sections": [
            {
                "title": "What to read first",
                "paragraphs": build_reader_intro_paragraphs(filing, metrics_map, previous_map),
                "bullets": split_bullets(build_highlight_lines(metrics_map, previous_map)),
            },
            {
                "title": "Key numbers",
                "paragraphs": build_reader_numbers_paragraphs(metrics_map, previous_map),
                "bullets": split_bullets(build_metric_lines(metrics_map, previous_map)),
            },
            {
                "title": "How to think about it",
                "paragraphs": build_reader_interpretation_paragraphs(metrics_map, previous_map),
                "bullets": split_bullets(build_interpretation_lines(metrics_map, previous_map)),
            },
            {
                "title": "What to watch next",
                "paragraphs": build_reader_watch_paragraphs(filing, metrics_map, previous_map),
                "bullets": split_bullets(build_risk_lines(filing, metrics_map, previous_map)),
            },
        ],
        "excerpt": build_excerpt(filing.filing_text),
    }


def build_summary_line(
    filing: Filing,
    metrics_map: dict[str, FinancialMetric],
    previous_map: dict[str, FinancialMetric],
) -> str:
    period = filing.report_date.isoformat() if filing.report_date else "not disclosed"
    company_name = filing.company.name
    revenue = metrics_map.get("revenue")
    net_income = metrics_map.get("net_income")
    operating_income = metrics_map.get("operating_income")

    scale_phrase = build_comparison_phrase(revenue, previous_map.get("revenue"), "top-line scale")
    profit_phrase = build_comparison_phrase(net_income, previous_map.get("net_income"), "profit quality")

    if revenue and net_income:
        return (
            f"{company_name}'s latest {filing.form_type} is ready for a quick first pass. "
            f"The cleanest starting point is revenue at {revenue.value} and net income at {net_income.value}. "
            f"Together they suggest {scale_phrase} and {profit_phrase}."
        )
    if revenue and operating_income:
        return (
            f"{company_name}'s latest {filing.form_type} is ready for a quick read. "
            f"Revenue at {revenue.value} gives the best signal on business scale, while operating income at {operating_income.value} adds early context on execution."
        )
    if revenue:
        return (
            f"{company_name}'s latest {filing.form_type} is ready for a quick read. "
            f"Revenue at {revenue.value} is the clearest figure available so far, so the first lens should be demand and business scale."
        )
    return (
        f"{company_name}'s latest {filing.form_type} has been captured for the period ending {period}. "
        "The brief is organized for a fast first-pass read now, with deeper structured coverage to follow as more clean metrics are matched."
    )


def build_metric_lines(
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> str:
    lines: list[str] = []
    for name in METRIC_PRIORITY:
        current = current_metrics.get(name)
        if not current:
            continue
        previous = previous_metrics.get(name)
        comparison = f"; prior comparable filing {previous.value}" if previous else ""
        unit_suffix = f" {current.unit}" if current.unit else ""
        lines.append(f"- {current.display_name}: {current.value}{unit_suffix}{comparison}")
    return "\n".join(lines) if lines else "- No stable core metrics were matched from free SEC companyfacts yet."


def build_highlight_lines(
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> str:
    lines: list[str] = []
    revenue = current_metrics.get("revenue")
    net_income = current_metrics.get("net_income")
    prev_revenue = previous_metrics.get("revenue")
    prev_profit = previous_metrics.get("net_income")

    if revenue and prev_revenue:
        lines.append(
            f"- Revenue is the first anchor: {revenue.value} this period versus {prev_revenue.value} in the prior comparable filing, which gives you the clearest sense of scale."
        )
    elif revenue:
        lines.append(
            f"- Revenue is the best starting point here, with reported scale at {revenue.value}."
        )

    if net_income and prev_profit:
        lines.append(
            f"- Net income frames the earnings outcome: {net_income.value} this period versus {prev_profit.value} previously."
        )
    elif net_income:
        lines.append(f"- Net income gives the cleanest read on earnings quality this period, at {net_income.value}.")

    operating_income = current_metrics.get("operating_income")
    if operating_income and not net_income:
        lines.append(
            f"- Operating income at {operating_income.value} is worth checking early because it can reveal whether core operations look firmer than headline earnings alone."
        )

    if not lines:
        lines.append("- This filing is best treated as a quick first-pass read until more structured metrics are layered in.")
    return "\n".join(lines)


def build_interpretation_lines(
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> str:
    lines: list[str] = []
    revenue = current_metrics.get("revenue")
    net_income = current_metrics.get("net_income")
    operating_income = current_metrics.get("operating_income")
    eps = current_metrics.get("eps_basic")
    prev_revenue = previous_metrics.get("revenue")
    prev_profit = previous_metrics.get("net_income")

    if revenue and prev_revenue and net_income and prev_profit:
        lines.append(
            f"- Read this filing through two lenses at once: scale and profitability. Revenue is {revenue.value} versus {prev_revenue.value} before, while net income is {net_income.value} versus {prev_profit.value}."
        )
    elif revenue and net_income:
        lines.append(
            f"- Even with limited context, two basics are already visible: business scale through revenue at {revenue.value}, and earnings outcome through net income at {net_income.value}."
        )
    elif revenue:
        lines.append(f"- The cleanest reading path right now is to focus on revenue at {revenue.value} and interpret the filing around demand and business scale.")

    if operating_income:
        lines.append(f"- Operating income at {operating_income.value} adds a useful check on core business profitability and cost discipline.")

    if eps:
        lines.append(f"- EPS at {eps.value} helps translate earnings into a per-share view that many readers can benchmark more quickly.")

    if not lines:
        lines.append("- For now, the filing is better suited to a quick qualitative read. This section will become sharper as more structured data is added.")
    return "\n".join(lines)


def build_risk_lines(
    filing: Filing,
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> str:
    lines: list[str] = []
    cash = current_metrics.get("cash")
    prev_cash = previous_metrics.get("cash")
    revenue = current_metrics.get("revenue")
    net_income = current_metrics.get("net_income")

    if cash and prev_cash:
        lines.append(f"- Cash and equivalents stand at {cash.value}, versus {prev_cash.value} in the prior comparable filing, so liquidity is worth monitoring over time.")
    elif cash:
        lines.append(f"- Cash and equivalents are currently recorded at {cash.value}, which is a useful early signal for balance-sheet resilience.")

    if revenue and not net_income:
        lines.append("- Revenue is available, but profit visibility is still incomplete, so the profitability sections deserve extra attention.")

    if filing.form_type == "8-K":
        lines.append("- Because this is an 8-K, the event itself matters more than the financial snapshot alone.")

    if not lines:
        lines.append("- No especially sharp structured risk signal stands out yet, but the filing is still best read alongside future updates and the original source text.")
    return "\n".join(lines)


def build_excerpt(filing_text: str | None) -> str:
    if not filing_text:
        return ""

    candidate_lines: list[str] = []
    for raw_line in filing_text.splitlines():
        line = " ".join(raw_line.split()).strip()
        if not is_human_readable_excerpt_line(line):
            continue
        candidate_lines.append(line)
        if len(candidate_lines) >= 3:
            break

    if candidate_lines:
        excerpt = " ".join(candidate_lines)
    else:
        excerpt = ""

    if not excerpt:
        return ""
    if len(excerpt) <= 520:
        return excerpt
    return f"{excerpt[:520]}..."


def split_bullets(content: str) -> list[str]:
    lines: list[str] = []
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("- "):
            lines.append(line[2:].strip())
        else:
            lines.append(line)
    return lines


def build_reader_intro_paragraphs(
    filing: Filing,
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> list[str]:
    revenue = current_metrics.get("revenue")
    net_income = current_metrics.get("net_income")
    period = filing.report_date.isoformat() if filing.report_date else "the disclosed period"
    paragraphs: list[str] = []

    if revenue and net_income:
        paragraphs.append(
            f"Start with the big picture for {filing.company.name}: this {filing.form_type} covers {period}, and the fastest way into it is to pair revenue with net income. "
            f"Revenue tells you how large the business was in the period, while net income helps you judge whether that scale translated into attractive earnings."
        )
    elif revenue:
        paragraphs.append(
            f"For this {filing.form_type}, revenue is the clearest first anchor. It gives you the cleanest sense of business scale for {filing.company.name}, even if profitability detail is still limited."
        )
    else:
        paragraphs.append(
            f"This filing is best approached as a first-pass read. The structure below pulls the most stable information forward first, then leaves the deeper context to the narrative and source excerpt."
        )

    if previous_metrics:
        paragraphs.append(
            "Because a prior comparable filing is available locally, you can read this brief as a change-over-time document rather than as an isolated snapshot."
        )
    return paragraphs


def build_reader_numbers_paragraphs(
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> list[str]:
    available = [current_metrics.get(name) for name in METRIC_PRIORITY if current_metrics.get(name)]
    if not available:
        return ["No stable core metrics were matched yet, so this section should be treated as directional rather than complete."]

    lead_metric = available[0]
    paragraph = (
        f"The key-number panel is ordered to reduce scanning time. It starts with {lead_metric.display_name.lower()} because that is usually the quickest orientation point, "
        "then adds profitability, liquidity, and per-share context where available."
    )
    if previous_metrics:
        paragraph += " When a prior comparable value is shown, treat it as a simple before-versus-now checkpoint rather than a full valuation model."
    return [paragraph]


def build_reader_interpretation_paragraphs(
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> list[str]:
    revenue = current_metrics.get("revenue")
    net_income = current_metrics.get("net_income")
    cash = current_metrics.get("cash")
    paragraphs: list[str] = []

    if revenue and net_income:
        paragraphs.append(
            f"A practical reading lens here is to ask whether the business is merely large or also converting that scale into earnings. "
            f"Revenue at {revenue.value} answers the first question; net income at {net_income.value} starts answering the second."
        )
    elif revenue:
        paragraphs.append(
            "Without a full profit picture, the best interpretation is to read this filing around scale, demand, and management commentary, then hold judgment on earnings quality more lightly."
        )
    elif net_income:
        paragraphs.append(
            "Profit is visible even if revenue context is thinner, so the main task is to judge whether the earnings figure feels durable once you read the underlying narrative."
        )

    if cash:
        paragraphs.append(
            f"Cash at {cash.value} adds a separate balance-sheet lens. Even when income statement numbers look strong, liquidity can change how resilient the business feels."
        )
    return paragraphs or ["This brief is designed to be a guided first read rather than a final verdict on the company."]


def build_reader_watch_paragraphs(
    filing: Filing,
    current_metrics: dict[str, FinancialMetric],
    previous_metrics: dict[str, FinancialMetric],
) -> list[str]:
    paragraphs: list[str] = []
    if filing.form_type == "8-K":
        paragraphs.append(
            "Because this is an 8-K, the headline event matters at least as much as the numeric snapshot. Read the filing with extra attention to management's stated reason for disclosure."
        )
    if current_metrics.get("revenue") and not current_metrics.get("net_income"):
        paragraphs.append(
            "Scale is visible, but profit quality is still incomplete. The next useful checkpoint is whether later filings fill in margin and earnings detail."
        )
    if previous_metrics:
        paragraphs.append(
            "If the current brief looks materially better or worse than the prior comparable filing, the follow-up question should be whether that change seems operational, one-off, or accounting-driven."
        )
    return paragraphs or ["The safest next step is to pair this brief with the original filing and watch how future updates confirm or challenge the first-pass impression."]


def build_reader_cards(
    filing: Filing,
    metrics_map: dict[str, FinancialMetric],
) -> list[dict[str, str]]:
    cards: list[dict[str, str]] = []
    revenue = metrics_map.get("revenue")
    net_income = metrics_map.get("net_income")
    cash = metrics_map.get("cash")
    eps = metrics_map.get("eps_basic")

    cards.append(
        {
            "title": "Company and filing",
            "value": f"{filing.company.ticker} / {filing.form_type}",
            "note": f"Reporting period {filing.report_date.isoformat() if filing.report_date else 'Not disclosed'}",
        }
    )
    if revenue:
        cards.append(
            {
                "title": "Revenue",
                "value": revenue.value,
                "note": "Best first lens for demand and scale",
            }
        )
    if net_income:
        cards.append(
            {
                "title": "Net income",
                "value": net_income.value,
                "note": "Primary read on earnings quality",
            }
        )
    elif eps:
        cards.append(
            {
                "title": "EPS",
                "value": eps.value,
                "note": "Useful per-share context",
            }
        )
    if cash:
        cards.append(
            {
                "title": "Cash and equivalents",
                "value": cash.value,
                "note": "Early signal for balance-sheet resilience",
            }
        )
    return cards[:4]


def build_reader_signals(
    filing: Filing,
    metrics_map: dict[str, FinancialMetric],
    previous_map: dict[str, FinancialMetric],
) -> list[dict[str, str]]:
    revenue = metrics_map.get("revenue")
    net_income = metrics_map.get("net_income")
    cash = metrics_map.get("cash")
    signals: list[dict[str, str]] = []

    if revenue:
        prev_revenue = previous_map.get("revenue")
        signals.append(
            build_signal(
                label="Scale",
                current=revenue,
                previous=prev_revenue,
                positive_note="Revenue is running ahead of the prior comparable filing.",
                negative_note="Revenue is softer than the prior comparable filing.",
                neutral_note="Revenue is currently the clearest anchor for business scale.",
            )
        )

    if net_income:
        prev_profit = previous_map.get("net_income")
        signals.append(
            build_signal(
                label="Profitability",
                current=net_income,
                previous=prev_profit,
                positive_note="Net income is pointing to firmer earnings quality than the prior comparable filing.",
                negative_note="Net income is weaker than the prior comparable filing, so earnings quality deserves more attention.",
                neutral_note="Net income is the best quick read on earnings quality in this filing.",
            )
        )

    if cash:
        prev_cash = previous_map.get("cash")
        signals.append(
            build_signal(
                label="Liquidity",
                current=cash,
                previous=prev_cash,
                positive_note="Cash is building against the prior comparable filing, which supports balance-sheet resilience.",
                negative_note="Cash is lower than the prior comparable filing, so liquidity deserves a closer look.",
                neutral_note="Cash is available as an early balance-sheet signal in this filing.",
            )
        )

    if filing.form_type == "8-K":
        signals.append(
            {
                "label": "Event context",
                "value": "Headline-driven",
                "tone": "neutral",
                "note": "Because this is an 8-K, the event itself matters more than trend analysis alone.",
            }
        )

    return signals[:4]


def build_signal(
    *,
    label: str,
    current: FinancialMetric,
    previous: FinancialMetric | None,
    positive_note: str,
    negative_note: str,
    neutral_note: str,
) -> dict[str, str]:
    if not previous:
        return {
            "label": label,
            "value": "Initial read",
            "tone": "neutral",
            "note": neutral_note,
        }

    current_number = parse_metric_number(current.value)
    previous_number = parse_metric_number(previous.value)
    if current_number is None or previous_number is None:
        return {
            "label": label,
            "value": "Context only",
            "tone": "neutral",
            "note": f"Current value {current.value}; prior comparable filing {previous.value}.",
        }

    if current_number > previous_number:
        return {"label": label, "value": "Improving", "tone": "positive", "note": positive_note}
    if current_number < previous_number:
        return {"label": label, "value": "Softer", "tone": "caution", "note": negative_note}
    return {"label": label, "value": "Stable", "tone": "neutral", "note": neutral_note}


def build_source_context(
    filing: Filing,
    metrics: list[FinancialMetric],
    previous_map: dict[str, FinancialMetric],
) -> dict:
    comparison_basis = (
        f"Compared with the prior {filing.form_type} on file."
        if previous_map
        else f"No earlier {filing.form_type} is stored locally yet."
    )
    return {
        "company": filing.company.name,
        "ticker": filing.company.ticker,
        "form_type": filing.form_type,
        "filing_date": filing.filing_date,
        "report_date": filing.report_date,
        "filing_url": filing.filing_url,
        "metrics_count": len(metrics),
        "comparison_basis": comparison_basis,
    }


def build_previous_metrics_map(filing: Filing) -> dict[str, FinancialMetric]:
    company_filings = list(filing.company.filings) if filing.company else []
    same_type_filings = [
        candidate
        for candidate in company_filings
        if candidate.id != filing.id and candidate.form_type == filing.form_type
    ]
    same_type_filings.sort(
        key=lambda item: (
            item.filing_date.isoformat() if item.filing_date else "",
            item.created_at.isoformat(),
        ),
        reverse=True,
    )
    previous_filing = same_type_filings[0] if same_type_filings else None
    if not previous_filing:
        return {}
    return {metric.metric_name: metric for metric in previous_filing.metrics}


def is_human_readable_excerpt_line(line: str) -> bool:
    if len(line) < 80:
        return False
    lowered = line.lower()
    blocked_tokens = (
        "us-gaap:",
        "xbrli:",
        "iso4217:",
        "linkbase",
        "http://fasb.org",
        "dei:",
        "namespace",
    )
    if any(token in lowered for token in blocked_tokens):
        return False
    digit_ratio = sum(char.isdigit() for char in line) / max(len(line), 1)
    if digit_ratio > 0.2:
        return False
    colon_ratio = line.count(":") / max(len(line.split()), 1)
    if colon_ratio > 0.4:
        return False
    return True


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


def build_comparison_phrase(
    current: FinancialMetric | None,
    previous: FinancialMetric | None,
    fallback: str,
) -> str:
    if not current:
        return fallback
    if not previous:
        if fallback == "top-line scale":
            return "clear business scale"
        if fallback == "profit quality":
            return "a visible earnings picture"
        return fallback

    current_number = parse_metric_number(current.value)
    previous_number = parse_metric_number(previous.value)
    if current_number is None or previous_number is None:
        return f"mixed visibility on {fallback}"
    if current_number > previous_number:
        return f"firmer {fallback} than the prior comparable filing"
    if current_number < previous_number:
        return f"softer {fallback} than the prior comparable filing"
    return f"largely stable {fallback} versus the prior comparable filing"
