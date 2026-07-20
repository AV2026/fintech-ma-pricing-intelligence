"""
Module 1 (cont.) — Filing Downloader

Downloads and archives raw filings identified by edgar_search.py into
data/raw_filings/, preserving a predictable naming convention so
filing_parser.py can find them deterministically.
"""

import hashlib
import re
import time
from pathlib import Path
from typing import Optional

import requests

RAW_FILINGS_DIR = Path(__file__).resolve().parent.parent / "data" / "raw_filings"
SEC_RATE_LIMIT_SECONDS = 0.15  # stay under SEC's 10 req/sec guideline
MAX_RETRIES = 3


def _slugify(text: Optional[str], max_len: int = 40) -> str:
    """Turns a company name into a filesystem-safe slug."""
    text = text or "unknown"
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return (text[:max_len] or "unknown")


def build_local_path(acquirer: str, target: str, form_type: str,
                      filing_url: str) -> Path:
    """
    Deterministic local filename, e.g.:
    data/raw_filings/ACQUIRER_TARGET_S-4_000118518526000166.htm

    Pulls the accession number from the EDGAR URL path itself (the
    18-digit folder segment, e.g. .../data/1419275/000118518526000166/...)
    rather than assuming a dashed format — EDGAR document URLs do not
    include dashes in that segment.

    If no accession number can be parsed (should be rare), falls back to
    a short hash of the full URL rather than a fixed placeholder string,
    so two different filings can never silently collide into the same
    local filename.
    """
    acc_match = re.search(r"/(\d{18})/", filing_url or "")
    accession = acc_match.group(1) if acc_match else None

    if not accession:
        accession = hashlib.sha1((filing_url or "").encode()).hexdigest()[:12]

    acquirer_slug = _slugify(acquirer)
    target_slug = _slugify(target)
    form_slug = _slugify(form_type or "UNKNOWN")

    filename = f"{acquirer_slug}_{target_slug}_{form_slug}_{accession}.htm"
    return RAW_FILINGS_DIR / filename


def download_filing(filing_url: str, dest_path: Path,
                     user_agent: str, max_retries: int = MAX_RETRIES) -> bool:
    """
    Downloads a single filing document from EDGAR to dest_path.
    Respects SEC_RATE_LIMIT_SECONDS between requests. Idempotent: skips
    if a non-empty file already exists at dest_path.

    Returns True on success (or already-downloaded), False on failure.
    """
    if not filing_url:
        print("  SKIP: empty filing_url")
        return False

    if dest_path.exists() and dest_path.stat().st_size > 0:
        print(f"  SKIP (already have it): {dest_path.name}")
        return True

    if not user_agent or "example.com" in user_agent:
        raise ValueError(
            "SEC_USER_AGENT is missing or still the placeholder — "
            "set it before downloading (see README / config.py)."
        )

    headers = {"User-Agent": user_agent}

    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.get(filing_url, headers=headers, timeout=30)
            time.sleep(SEC_RATE_LIMIT_SECONDS)

            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "").lower()
                if "html" not in content_type and "text" not in content_type:
                    print(f"  FAIL (content-type={content_type!r}): {filing_url}")
                    return False
                if len(resp.content) == 0:
                    print(f"  FAIL (empty response body, attempt {attempt}/{max_retries}): {filing_url}")
                    time.sleep(2 ** attempt)
                    continue
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                dest_path.write_bytes(resp.content)
                print(f"  OK: {dest_path.name} ({len(resp.content):,} bytes)")
                return True

            elif resp.status_code == 429:
                wait = 2 ** attempt
                print(f"  429 rate-limited, waiting {wait}s "
                      f"(attempt {attempt}/{max_retries})")
                time.sleep(wait)

            else:
                print(f"  FAIL status={resp.status_code}: {filing_url}")
                return False

        except requests.RequestException as exc:
            wait = 2 ** attempt
            print(f"  ERROR {exc!r}, retrying in {wait}s "
                  f"(attempt {attempt}/{max_retries})")
            time.sleep(wait)

    print(f"  GAVE UP after {max_retries} attempts: {filing_url}")
    return False


def download_all(deal_rows, user_agent: str) -> list[Path]:
    """
    Iterates over deal rows (anything with acquirer/target/form_type/
    filing_url keys — sqlite3.Row objects or plain dicts both work) and
    downloads every filing, skipping ones already on disk.

    Returns the list of local paths that now exist (success or
    already-present); failures are logged and omitted from the list.
    """
    RAW_FILINGS_DIR.mkdir(parents=True, exist_ok=True)

    downloaded_paths = []
    ok_count = 0
    fail_count = 0
    skip_count = 0

    for i, row in enumerate(deal_rows, start=1):
        acquirer = row["acquirer"]
        target = row["target"]
        form_type = row["form_type"]
        filing_url = row["filing_url"]

        dest_path = build_local_path(acquirer, target, form_type, filing_url)
        print(f"[{i}/{len(deal_rows)}] {acquirer} / {target} ({form_type})")

        already_had_it = dest_path.exists() and dest_path.stat().st_size > 0
        success = download_filing(filing_url, dest_path, user_agent)

        if success:
            downloaded_paths.append(dest_path)
            if already_had_it:
                skip_count += 1
            else:
                ok_count += 1
        else:
            fail_count += 1

    print(f"\nDone. {ok_count} new, {skip_count} already present, "
          f"{fail_count} failed, out of {len(deal_rows)} total.")
    return downloaded_paths


if __name__ == "__main__":
    print(f"Raw filings directory: {RAW_FILINGS_DIR}")