from datetime import date

from app.services.metrics import MetricDefinition, extract_metric, format_metric_value


def test_extract_metric_prefers_exact_report_date() -> None:
    companyfacts = {
        "facts": {
            "us-gaap": {
                "Revenues": {
                    "units": {
                        "USD": [
                            {"end": "2024-12-31", "filed": "2025-01-25", "val": 1200000000},
                            {"end": "2025-03-31", "filed": "2025-04-20", "val": 1500000000},
                        ]
                    }
                }
            }
        }
    }
    definition = MetricDefinition(
        metric_name="revenue",
        display_name="营收",
        taxonomy="us-gaap",
        concepts=("Revenues",),
        preferred_units=("USD",),
    )

    result = extract_metric(companyfacts, definition, date(2025, 3, 31), date(2025, 4, 25))

    assert result is not None
    assert result["val"] == 1500000000


def test_format_metric_value_supports_billions_and_eps() -> None:
    assert format_metric_value(1500000000, "revenue") == "1.50B"
    assert format_metric_value(3.14159, "eps_basic") == "3.14"
