"""
Module 1 — SEC EDGAR Deal Discovery

Automatically search SEC EDGAR full-text search for fintech M&A
transactions (S-4, 8-K, DEFM14A) filed in a given date range.

100% FREE — no API key required. SEC only requires a descriptive
User-Agent header identifying you on every request.

Full text search only indexes filings from 2001 onward, and is rate
limited to roughly 10 requests/second — SEC_RATE_LIMIT_SECONDS below
keeps us well under that even during a large backfill.
"""

import time
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

import requests

EDGAR_FULL_TEXT_SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"
TARGET_FORMS = ["S-4", "8-K", "DEFM14A"]
FINTECH_KEYWORDS = [
    "payments",
    "fintech",
    "digital banking",
    "lending platform",
    "financial technology",
    "neobank",
    "payment processing",
]
SEC_RATE_LIMIT_SECONDS = 0.15  # ~6-7 req/sec, safely under SEC's guidance
RESULTS_PER_PAGE = 10  # fixed by the EDGAR full text search API


@dataclass
class DealCandidate:
    """A single candidate M&A transaction discovered on EDGAR."""
    acquirer: Optional[str] = None
    target: Optional[str] = None
    announcement_date: Optional[str] = None  # ISO string, e.g. "2024-01-15"
    filing_url: Optional[str] = None
    form_type: Optional[str] = None
    industry: Optional[str] = None
    deal_status: Optional[str] = None  # announced / completed / terminated
    cik_acquirer: Optional[str] = None
    cik_target: Optional[str] = None
    raw_hit: dict = field(default_factory=dict)


def search_edgar_full_text(query: str, user_agent: str,
                            forms: list[str] = TARGET_FORMS,
                            start_date: Optional[date] = None,
                            end_date: Optional[date] = None,
                            max_results: int = 100) -> list[dict]:
    """
    Queries the EDGAR full-text search API for filings matching `query`,
    restricted to `forms` and an optional date range. Handles pagination
    automatically up to max_results.

    Returns a list of raw "hit" dicts as returned by the API.
    """
    if not user_agent or "example.com" in user_agent:
        raise ValueError(
            "You must set a real SEC_USER_AGENT (your name + email) "
            "before querying EDGAR. See config.py."
        )

    headers = {"User-Agent": user_agent}
    all_hits: list[dict] = []
    offset = 0

    while len(all_hits) < max_results:
        params = {
            "q": query,
            "forms": ",".join(forms),
        }
        if start_date:
            params["dateRange"] = "custom"
            params["startdt"] = start_date.isoformat()
        if end_date:
            params["dateRange"] = "custom"
            params["enddt"] = end_date.isoformat()
        if offset:
            params["from"] = offset

        response = requests.get(
            EDGAR_FULL_TEXT_SEARCH_URL,
            headers=headers,
            params=params,
            timeout=15,
        )
        response.raise_for_status()
        payload = response.json()

        hits = payload.get("hits", {}).get("hits", [])
        if not hits:
            break

        all_hits.extend(hits)
        offset += RESULTS_PER_PAGE

        total_available = payload.get("hits", {}).get("total", {}).get("value", 0)
        if offset >= total_available:
            break

        time.sleep(SEC_RATE_LIMIT_SECONDS)

    return all_hits[:max_results]


def classify_as_fintech(display_names: list[str], form_snippet: str = "") -> bool:
    """
    Lightweight keyword classifier — coarse first-pass filter. Will have
    false positives/negatives; Module 2 + a SIC-code cross-check refines
    this later.
    """
    haystack = " ".join(display_names).lower() + " " + form_snippet.lower()
    return any(keyword in haystack for keyword in FINTECH_KEYWORDS)


def _hit_to_candidate(hit: dict) -> DealCandidate:
    """Converts one raw EDGAR full-text search hit into a DealCandidate."""
    source = hit.get("_source", {})
    display_names = source.get("display_names", [])

    acquirer = display_names[0] if len(display_names) > 0 else None
    target = display_names[1] if len(display_names) > 1 else None

    accession_no_dashes = hit.get("_id", "").split(":")[0].replace("-", "")
    cik = source.get("ciks", [None])[0]
    filing_url = None
    if cik and accession_no_dashes:
        filing_url = (
            f"https://www.sec.gov/Archives/edgar/data/"
            f"{cik.lstrip('0')}/{accession_no_dashes}/{hit.get('_id', '').split(':')[-1]}"
        )

    return DealCandidate(
        acquirer=acquirer,
        target=target,
        announcement_date=source.get("file_date"),
        filing_url=filing_url,
        form_type=source.get("root_form") or source.get("form"),
        cik_acquirer=cik,
        raw_hit=hit,
    )


def discover_fintech_deals(start_date: date, end_date: date,
                            user_agent: str,
                            max_results_per_keyword: int = 50) -> list[DealCandidate]:
    """
    Orchestrates the discovery pipeline: search each keyword -> convert to
    DealCandidate -> dedupe by filing_url -> classify_as_fintech safety
    filter -> return clean list. Entirely free.
    """
    seen_urls: set[str] = set()
    candidates: list[DealCandidate] = []

    for keyword in FINTECH_KEYWORDS:
        hits = search_edgar_full_text(
            query=keyword,
            user_agent=user_agent,
            start_date=start_date,
            end_date=end_date,
            max_results=max_results_per_keyword,
        )
        for hit in hits:
            candidate = _hit_to_candidate(hit)
            if candidate.filing_url in seen_urls:
                continue
            display_names = hit.get("_source", {}).get("display_names", [])
            if not classify_as_fintech(display_names, keyword):
                continue
            seen_urls.add(candidate.filing_url)
            candidates.append(candidate)

        time.sleep(SEC_RATE_LIMIT_SECONDS)

    return candidates

if __name__ == "__main__":
    import os

    sec_user_agent = os.environ.get("SEC_USER_AGENT", "")
    deals = discover_fintech_deals(
        start_date=date(2024, 1, 1),
        end_date=date.today(),
        user_agent=sec_user_agent,
        max_results_per_keyword=20,
    )
    print(f"Discovered {len(deals)} candidate fintech deals")
    for d in deals[:10]:
        print(f"  {d.form_type:8s}  {d.announcement_date}  {d.acquirer} / {d.target}")
        
