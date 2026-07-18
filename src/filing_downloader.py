"""
Module 1 (cont.) — Filing Downloader

Downloads and archives raw filings identified by edgar_search.py into
data/raw_filings/, preserving a predictable naming convention so
filing_parser.py can find them deterministically.
"""

import os
import time
from pathlib import Path
from typing import Optional

RAW_FILINGS_DIR = Path(__file__).resolve().parent.parent / "data" / "raw_filings"
SEC_RATE_LIMIT_SECONDS = 0.15  # stay under SEC's 10 req/sec guideline


def build_local_path(acquirer: str, target: str, form_type: str,
                      filing_url: str) -> Path:
    """
    Deterministic local filename, e.g.:
    data/raw_filings/ACQUIRER_TARGET_S-4_20240115.htm

    TODO: implement slug-safe filename construction.
    """
    raise NotImplementedError


def download_filing(filing_url: str, dest_path: Path,
                     user_agent: str) -> bool:
    """
    Downloads a single filing document from EDGAR to dest_path.
    Respects SEC_RATE_LIMIT_SECONDS between requests.

    Returns True on success, False on failure (and logs the reason).

    TODO: implement with requests.get, retries with backoff, and
    Content-Type validation (htm/html/txt only).
    """
    raise NotImplementedError


def download_all(deal_candidates: list, user_agent: str) -> list[Path]:
    """
    Iterates over DealCandidate objects from edgar_search.py and downloads
    every filing, skipping files that already exist locally (idempotent).

    TODO: implement, respecting SEC_RATE_LIMIT_SECONDS via time.sleep().
    """
    raise NotImplementedError


if __name__ == "__main__":
    print(f"Raw filings directory: {RAW_FILINGS_DIR}")
