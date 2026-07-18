"""
Module 1 — SEC EDGAR Deal Discovery

Automatically search SEC EDGAR full-text search and submissions APIs for
fintech M&A transactions (S-4, 8-K, DEFM14A) filed in the last 3-5 years.

Public endpoints used (no API key required):
    - Full text search: https://efts.sec.gov/LATEST/search-index?q=...&forms=S-4
    - Submissions:       https://data.sec.gov/submissions/CIK{cik}.json
    - Company tickers:   https://www.sec.gov/files/company_tickers.json

SEC requires a descriptive User-Agent header on every request
(e.g. "Name email@domain.com") — set this in config before running.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

EDGAR_FULL_TEXT_SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"
EDGAR_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
TARGET_FORMS = ["S-4", "8-K", "DEFM14A"]
FINTECH_KEYWORDS = [
    "payments", "fintech", "digital banking", "lending platform",
    "financial technology", "neobank", "payment processing",
]


@dataclass
class DealCandidate:
    """A single candidate M&A transaction discovered on EDGAR."""
    acquirer: Optional[str] = None
    target: Optional[str] = None
    announcement_date: Optional[date] = None
    filing_url: Optional[str] = None
    form_type: Optional[str] = None
    industry: Optional[str] = None
    deal_status: Optional[str] = None  # announced / completed / terminated
    cik_acquirer: Optional[str] = None
    cik_target: Optional[str] = None
    raw_hit: dict = field(default_factory=dict)


def search_edgar_full_text(query: str, forms: list[str] = TARGET_FORMS,
                            start_date: Optional[date] = None,
                            end_date: Optional[date] = None) -> list[dict]:
    """
    Query the EDGAR full-text search API for filings matching `query`
    restricted to `forms` and an optional date range.

    TODO: implement pagination (EDGAR full text search returns 10 hits/page,
    max 10,000 hits per query — chunk by date range if needed).
    """
    raise NotImplementedError


def classify_as_fintech(filing_text_snippet: str) -> bool:
    """
    Lightweight keyword classifier to filter full-text search hits down to
    fintech-relevant deals before the more expensive parsing/AI steps run.

    TODO: replace with a proper SIC-code check (fintech-adjacent SIC codes:
    6199, 7372, 7389, 6221, 6211) cross-referenced against company facts.
    """
    raise NotImplementedError


def discover_fintech_deals(start_date: date, end_date: date) -> list[DealCandidate]:
    """
    Orchestrates the discovery pipeline:
      1. Run search_edgar_full_text() for each form type + keyword combo
      2. Deduplicate hits by (acquirer, target, announcement_date)
      3. Filter with classify_as_fintech()
      4. Return a clean list of DealCandidate objects ready for downloading

    TODO: implement.
    """
    raise NotImplementedError


if __name__ == "__main__":
    # Quick manual smoke test during development
    deals = discover_fintech_deals(date(2021, 1, 1), date.today())
    print(f"Discovered {len(deals)} candidate fintech deals")
