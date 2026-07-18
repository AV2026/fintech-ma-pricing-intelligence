"""
Module 2 — Filing Parsing

Parses raw S-4 / 8-K / DEFM14A HTML filings and locates the specific
sections an analyst would read for M&A diligence:

    - Background of the Merger
    - Opinion of Financial Advisor
    - Reasons for the Merger
    - Unaudited / Selected Financial Data
    - Purchase Price / Consideration
    - Fairness Opinion
    - Synergies
    - Risk Factors
    - Timeline of negotiations

Uses BeautifulSoup4 + lxml for HTML parsing. Output is cleaned plain text
per section, stored via database.py for downstream use by
financial_extractor.py and ai_extractor.py.
"""

from dataclasses import dataclass, field
from pathlib import Path

SECTION_HEADERS = {
    "background_of_merger": ["Background of the Merger"],
    "financial_advisor_opinion": ["Opinion of", "Financial Advisor"],
    "reasons_for_merger": ["Reasons for the Merger"],
    "unaudited_financials": ["Unaudited", "Financial Statements"],
    "selected_financial_data": ["Selected Financial Data"],
    "purchase_price": ["Purchase Price", "Merger Consideration"],
    "fairness_opinion": ["Fairness Opinion"],
    "synergies": ["Synergies"],
    "risk_factors": ["Risk Factors"],
}


@dataclass
class ParsedFiling:
    """Cleaned text extracted from one filing, keyed by section."""
    source_path: Path
    sections: dict = field(default_factory=dict)  # section_key -> text
    full_text: str = ""


def load_html(path: Path) -> str:
    """Reads a raw filing file from disk. TODO: implement, handle encoding."""
    raise NotImplementedError


def strip_boilerplate(html: str) -> str:
    """
    Removes SEC EDGAR wrapper markup, XBRL tags, and non-content noise
    before section extraction.

    TODO: implement with BeautifulSoup(html, "lxml").
    """
    raise NotImplementedError


def locate_sections(clean_text: str) -> dict:
    """
    Scans clean_text for each entry in SECTION_HEADERS and extracts the
    text between that heading and the next recognized heading.

    TODO: implement heading-boundary detection (regex on heading patterns
    + all-caps / bold heading heuristics common in SEC filings).
    """
    raise NotImplementedError


def parse_filing(path: Path) -> ParsedFiling:
    """Full pipeline: load -> strip -> locate sections -> return ParsedFiling."""
    raise NotImplementedError


if __name__ == "__main__":
    print("filing_parser.py — run via database.py ingestion pipeline")
