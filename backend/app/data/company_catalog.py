from __future__ import annotations

from typing import Any


CATALOG_GROUPS: list[dict[str, Any]] = [
    {
        "slug": "us-popular",
        "title": "US Large Caps",
        "description": "A strong starting set for first-time users: liquid names, familiar stories, and consistent filing coverage.",
        "availability": "live",
        "companies": [
            {"ticker": "AAPL", "name": "Apple", "region": "United States", "market": "NASDAQ", "tag": "Consumer hardware", "topics": ["beginner-friendly", "consumer", "us-large-caps"]},
            {"ticker": "MSFT", "name": "Microsoft", "region": "United States", "market": "NASDAQ", "tag": "Cloud software", "topics": ["ai", "cloud", "beginner-friendly", "us-large-caps"]},
            {"ticker": "NVDA", "name": "NVIDIA", "region": "United States", "market": "NASDAQ", "tag": "AI semiconductors", "topics": ["ai", "semiconductors", "us-large-caps"]},
            {"ticker": "AMZN", "name": "Amazon", "region": "United States", "market": "NASDAQ", "tag": "Commerce and cloud", "topics": ["cloud", "consumer", "us-large-caps"]},
            {"ticker": "TSLA", "name": "Tesla", "region": "United States", "market": "NASDAQ", "tag": "EVs", "topics": ["ev", "beginner-friendly", "us-large-caps"]},
            {"ticker": "META", "name": "Meta", "region": "United States", "market": "NASDAQ", "tag": "Digital advertising", "topics": ["ai", "consumer", "us-large-caps"]},
        ],
    },
    {
        "slug": "china-adr",
        "title": "China ADRs",
        "description": "These China-linked companies currently work because they file into the SEC ecosystem.",
        "availability": "live",
        "companies": [
            {"ticker": "BABA", "name": "Alibaba", "region": "China", "market": "NYSE", "tag": "E-commerce", "topics": ["china", "beginner-friendly", "consumer"]},
            {"ticker": "JD", "name": "JD.com", "region": "China", "market": "NASDAQ", "tag": "Retail", "topics": ["china", "consumer"]},
            {"ticker": "PDD", "name": "PDD Holdings", "region": "China", "market": "NASDAQ", "tag": "E-commerce", "topics": ["china", "consumer"]},
            {"ticker": "BIDU", "name": "Baidu", "region": "China", "market": "NASDAQ", "tag": "Search and AI", "topics": ["china", "ai"]},
            {"ticker": "NIO", "name": "NIO", "region": "China", "market": "NYSE", "tag": "EVs", "topics": ["china", "ev"]},
            {"ticker": "LI", "name": "Li Auto", "region": "China", "market": "NASDAQ", "tag": "EVs", "topics": ["china", "ev"]},
            {"ticker": "XPEV", "name": "XPeng", "region": "China", "market": "NYSE", "tag": "EVs", "topics": ["china", "ev"]},
            {"ticker": "TME", "name": "Tencent Music", "region": "China", "market": "NYSE", "tag": "Streaming", "topics": ["china", "consumer"]},
        ],
    },
    {
        "slug": "cn-hk-planned",
        "title": "Mainland China / Hong Kong",
        "description": "High-interest names already included in discovery. Native China and Hong Kong disclosure support is planned next.",
        "availability": "planned",
        "companies": [
            {"ticker": "0700.HK", "name": "Tencent", "region": "Hong Kong", "market": "HKEX", "tag": "Internet", "topics": ["china", "ai"]},
            {"ticker": "9988.HK", "name": "Alibaba", "region": "Hong Kong", "market": "HKEX", "tag": "E-commerce", "topics": ["china", "consumer"]},
            {"ticker": "1211.HK", "name": "BYD", "region": "Hong Kong", "market": "HKEX", "tag": "EVs", "topics": ["china", "ev"]},
            {"ticker": "600519.SH", "name": "Kweichow Moutai", "region": "Mainland China", "market": "SSE", "tag": "Consumer", "topics": ["china", "consumer"]},
            {"ticker": "300750.SZ", "name": "CATL", "region": "Mainland China", "market": "SZSE", "tag": "Batteries", "topics": ["china", "ev"]},
            {"ticker": "601318.SH", "name": "Ping An", "region": "Mainland China", "market": "SSE", "tag": "Financials", "topics": ["china"]},
        ],
    },
]


DISCOVERY_TOPICS: list[dict[str, Any]] = [
    {
        "slug": "ai",
        "title": "AI",
        "description": "Chip, cloud, and platform names that users usually check first when they want an AI-related earnings starting point.",
        "query_hint": "AI",
    },
    {
        "slug": "china",
        "title": "China",
        "description": "China-linked names across ADR, Hong Kong, and mainland listings, ranked to surface the fastest live reading paths first.",
        "query_hint": "China",
    },
    {
        "slug": "ev",
        "title": "EV",
        "description": "Electric-vehicle names across the U.S. and China, useful when users want one theme with different business models and filing histories.",
        "query_hint": "EV",
    },
    {
        "slug": "cloud",
        "title": "Cloud",
        "description": "Cloud infrastructure and software names where business scale and recurring demand are usually central to the reading flow.",
        "query_hint": "Cloud",
    },
    {
        "slug": "beginner-friendly",
        "title": "Beginner-Friendly",
        "description": "A lighter on-ramp with companies that are familiar, often already have readable briefs, and are easier for first-time users to interpret.",
        "query_hint": "Apple",
    },
]


def get_company_catalog() -> list[dict[str, Any]]:
    return CATALOG_GROUPS


def get_discovery_topics() -> list[dict[str, Any]]:
    topics: list[dict[str, Any]] = []
    for topic in DISCOVERY_TOPICS:
        matched_companies = [
            company
            for group in CATALOG_GROUPS
            for company in group["companies"]
            if topic["slug"] in company.get("topics", [])
        ]
        availability = "live" if any(
            group["availability"] == "live" and topic["slug"] in company.get("topics", [])
            for group in CATALOG_GROUPS
            for company in group["companies"]
        ) else "planned"
        topics.append(
            {
                **topic,
                "availability": availability,
                "company_count": len(matched_companies),
                "sample_tickers": [company["ticker"] for company in matched_companies[:4]],
            }
        )
    return topics


def find_catalog_company(ticker: str) -> dict[str, Any] | None:
    normalized = ticker.strip().upper()
    for group in CATALOG_GROUPS:
        for company in group["companies"]:
            if company["ticker"].upper() == normalized:
                return {
                    **company,
                    "group_slug": group["slug"],
                    "group_title": group["title"],
                    "availability": group["availability"],
                }
    return None
