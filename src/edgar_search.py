"""
Module 1 — SEC EDGAR Deal Discovery (v3 — negative filtering + tighter Tier 1)

Lessons from a real test run (v2):
  - A single generic word like "payments" matches almost ANY merger
    document's boilerplate ("payment of the merger consideration"), so
    it was pulling in power utilities, metals companies, and biotech
    reverse mergers that have nothing to do with fintech. Tier 1 now
    only uses distinctive multi-word phrases or genuinely rare terms.
  - Company names that are obviously wrong-industry (Pharmaceuticals,
    Therapeutics, Oncology, Power & Light, Silica, etc.) are excluded
    via NEGATIVE_KEYWORDS at zero extra network cost — the giveaway is
    usually right there in the entity name.
  - Duplicate rows per company (S-4/A amendments) are expected SEC
    behavior, not a bug — collapsing them into one row per deal is
    deferred to Module 2 (filing_parser.py), which will read the actual
    filing content anyway.

100% FREE — no API key required, just a descriptive User-Agent.
"""

import time
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

import requests

EDGAR_FULL_TEXT_SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"

TIER1_FORMS = ["S-4", "DEFM14A"]
TIER2_FORMS = ["8-K"]

TIER1_FINTECH_TERMS = [
    '"payment processing"',
    '"digital banking"',
    "fintech",
    "neobank",
    '"lending platform"',
]

FINTECH_KEYWORDS = [
    "payments",
    "fintech",
    "digital banking",
    "lending platform",
    "financial technology",
    "neobank",
    "payment processing",
]

MERGER_SIGNAL_PHRASES = [
    "merger agreement",
    "agreement and plan of merger",
    "definitive agreement",
    "to be acquired",
]

NEGATIVE_KEYWORDS = [
    "pharmaceutical", "pharmaceuticals", "biopharma", "biopharmaceutical",
    "biopharmaceuticals", "biosciences", "therapeutics", "oncology",
    "power & light", "power and light", "electric", "silica", "mining",
    "steel", "distilling", "distillery", "nuclear energy", "aerospace",
    "helium", "chemical co",
]

SEC_RATE_LIMIT_SECONDS = 0.15
RESULTS_PER_PAGE = 10


@dataclass
class DealCandidate:
    acquirer: Optional[str] = None
    target: Optional[str] = None
    announcement_date: Optional[str] = None
    filing_url: Optional[str] = None
    form_type: Optional[str] = None
    industry: Optional[str] = None
    deal_status: Optional[str] = None
    cik_acquirer: Optional[str] = None
    cik_target: Optional[str] = None
    match_tier: Optional[str] = None
    raw_hit: dict = field(default_factory=dict)


def _validate_user_agent(user_agent: str) -> None:
    if not user_agent or "example.com" in user_agent:
        raise ValueError(
            "You must set a real SEC_USER_AGENT (your name + email) "
            "before querying EDGAR."
        )


def search_edgar_full_text(query: str, user_agent: str,
                            forms: list[str],
                            start_date: Optional[date] = None,
                            end_date: Optional[date] = None,
                            max_results: int = 50) -> list[dict]:
    _validate_user_agent(user_agent)
    headers = {"User-Agent": user_agent}
    all_hits: list[dict] = []
    offset = 0

    while len(all_hits) < max_results:
        params = {"q": query, "forms": ",".join(forms)}
        if start_date:
            params["dateRange"] = "custom"
            params["startdt"] = start_date.isoformat()
        if end_date:
            params["dateRange"] = "custom"
            params["enddt"] = end_date.isoformat()
        if offset:
            params["from"] = offset

        response = requests.get(EDGAR_FULL_TEXT_SEARCH_URL, headers=headers,
                                 params=params, timeout=15)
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


def fails_negative_filter(display_names: list[str]) -> bool:
    """True if any entity name contains an obvious wrong-industry term."""
    haystack = " ".join(display_names).lower()
    return any(neg in haystack for neg in NEGATIVE_KEYWORDS)


def _hit_to_candidate(hit: dict, match_tier: str) -> DealCandidate:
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
        deal_status="announced",
        match_tier=match_tier,
        raw_hit=hit,
    )


def discover_fintech_deals(start_date: date, end_date: date,
                            user_agent: str,
                            max_results_per_query: int = 20) -> list[DealCandidate]:
    seen_urls: set[str] = set()
    candidates: list[DealCandidate] = []

    for term in TIER1_FINTECH_TERMS:
        hits = search_edgar_full_text(
            query=term, user_agent=user_agent, forms=TIER1_FORMS,
            start_date=start_date, end_date=end_date,
            max_results=max_results_per_query,
        )
        for hit in hits:
            source = hit.get("_source", {})
            display_names = source.get("display_names", [])
            if fails_negative_filter(display_names):
                continue
            candidate = _hit_to_candidate(hit, match_tier="form_guaranteed")
            if candidate.filing_url and candidate.filing_url not in seen_urls:
                seen_urls.add(candidate.filing_url)
                candidates.append(candidate)
        time.sleep(SEC_RATE_LIMIT_SECONDS)

    for keyword in FINTECH_KEYWORDS:
        for phrase in MERGER_SIGNAL_PHRASES:
            compound_query = f'{keyword} "{phrase}"'
            hits = search_edgar_full_text(
                query=compound_query, user_agent=user_agent, forms=TIER2_FORMS,
                start_date=start_date, end_date=end_date,
                max_results=max_results_per_query,
            )
            for hit in hits:
                source = hit.get("_source", {})
                display_names = source.get("display_names", [])
                if fails_negative_filter(display_names):
                    continue
                candidate = _hit_to_candidate(hit, match_tier="keyword_filtered")
                if candidate.filing_url and candidate.filing_url not in seen_urls:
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
        max_results_per_query=10,
    )
    print(f"Discovered {len(deals)} candidate fintech deals")
    for d in deals[:15]:
        print(f"  [{d.match_tier:16s}] {d.form_type:8s} {d.announcement_date}  "
              f"{d.acquirer} / {d.target}")