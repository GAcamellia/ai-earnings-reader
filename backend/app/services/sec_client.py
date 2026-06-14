from __future__ import annotations

from datetime import date
from typing import Any

import httpx
from bs4 import BeautifulSoup

from app.core.config import get_settings


class SecClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.sec_base_url.rstrip("/")
        self.www_url = settings.sec_www_url.rstrip("/")
        self.headers = {
            "User-Agent": settings.sec_user_agent,
            "Accept-Encoding": "gzip, deflate",
        }

    async def _get_json(self, url: str) -> dict[str, Any]:
        async with httpx.AsyncClient(headers=self.headers, timeout=30.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()

    async def _get_text(self, url: str) -> str:
        async with httpx.AsyncClient(headers=self.headers, timeout=30.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text

    async def find_company(self, ticker: str) -> dict[str, str]:
        payload = await self._get_json(f"{self.www_url}/files/company_tickers.json")
        for item in payload.values():
            if item["ticker"].upper() == ticker.upper():
                cik = str(item["cik_str"]).zfill(10)
                return {"ticker": item["ticker"].upper(), "name": item["title"], "cik": cik}
        raise ValueError(f"Ticker {ticker.upper()} was not found in SEC company_tickers.json")

    async def get_latest_filing(self, cik: str, form_types: list[str]) -> dict[str, Any]:
        filings = await self.list_recent_filings(cik, form_types=form_types, limit=1)
        if filings:
            return filings[0]
        raise ValueError(f"No filings found for forms: {', '.join(form_types)}")

    async def list_recent_filings(
        self,
        cik: str,
        form_types: list[str] | None = None,
        limit: int = 12,
    ) -> list[dict[str, Any]]:
        payload = await self._get_json(f"{self.base_url}/submissions/CIK{cik}.json")
        recent = payload.get("filings", {}).get("recent", {})
        forms = recent.get("form", [])
        matched: list[dict[str, Any]] = []
        for index, form in enumerate(forms):
            if form_types and form not in form_types:
                continue
            accession_number = recent["accessionNumber"][index]
            primary_document = recent["primaryDocument"][index]
            filing_date = self._parse_date(recent["filingDate"][index])
            report_date = self._parse_date(recent["reportDate"][index])
            filing_url = self._build_filing_url(cik, accession_number, primary_document)
            matched.append(
                {
                    "form_type": form,
                    "accession_number": accession_number,
                    "primary_document": primary_document,
                    "filing_date": filing_date,
                    "report_date": report_date,
                    "filing_url": filing_url,
                }
            )
            if len(matched) >= limit:
                break
        return matched

    async def download_filing_text(self, filing_url: str) -> str:
        html = await self._get_text(filing_url)
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text("\n", strip=True)
        return "\n".join(line for line in text.splitlines() if line.strip())

    async def get_companyfacts(self, cik: str) -> dict[str, Any]:
        return await self._get_json(f"{self.base_url}/api/xbrl/companyfacts/CIK{cik}.json")

    def _build_filing_url(self, cik: str, accession_number: str, primary_document: str) -> str:
        cik_no_leading_zero = str(int(cik))
        accession_number_no_dash = accession_number.replace("-", "")
        return (
            f"{self.www_url}/Archives/edgar/data/"
            f"{cik_no_leading_zero}/{accession_number_no_dash}/{primary_document}"
        )

    @staticmethod
    def _parse_date(value: str | None) -> date | None:
        if not value:
            return None
        return date.fromisoformat(value)
