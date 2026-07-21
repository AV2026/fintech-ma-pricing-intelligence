"""
For every accession where multiple deal rows point to different documents
within the same filing package (the 13 collisions found by
check_collisions.py), fetch the official EDGAR filing index for that
accession and overwrite the locally saved file with whichever document's
SEC-assigned Type actually matches the deal's form_type — e.g. keep the
real "8-K" document, not an "EX-99.1" press release that happened to
match the search keywords.
"""

import os
import re
import time
from collections import defaultdict

import requests
from bs4 import BeautifulSoup

from src import database
from src.filing_downloader import build_local_path, RAW_FILINGS_DIR

SEC_RATE_LIMIT_SECONDS = 0.15


def get_accession_index(cik: str, accession: str, user_agent: str):
    """Fetches and parses the EDGAR filing index table for one accession.
    Returns a list of (document_filename, type_str) tuples."""
    acc_dashed = f"{accession[0:10]}-{accession[10:12]}-{accession[12:]}"
    index_url = (f"https://www.sec.gov/Archives/edgar/data/{cik}/"
                 f"{accession}/{acc_dashed}-index.htm")

    resp = requests.get(index_url, headers={"User-Agent": user_agent}, timeout=30)
    time.sleep(SEC_RATE_LIMIT_SECONDS)
    if resp.status_code != 200:
        print(f"    could not fetch index ({resp.status_code}): {index_url}")
        return []

    soup = BeautifulSoup(resp.content, "lxml")
    results = []
    table = soup.find("table", class_="tableFile")
    if not table:
        print(f"    no document table found on index page: {index_url}")
        return []

    for row in table.find_all("tr")[1:]:  # skip header row
        cells = row.find_all("td")
        if len(cells) < 4:
            continue
        doc_link = cells[2].find("a")
        doc_name = doc_link.text.strip() if doc_link else cells[2].text.strip()
        type_str = cells[3].text.strip()
        results.append((doc_name, type_str))

    return results


def normalize_form(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())


def run():
    user_agent = os.environ.get("SEC_USER_AGENT", "")

    with database.get_connection() as conn:
        rows = conn.execute(
            "SELECT acquirer, target, form_type, filing_url FROM deals "
            "WHERE filing_url IS NOT NULL"
        ).fetchall()

    groups = defaultdict(list)
    for row in rows:
        local_path = build_local_path(row["acquirer"], row["target"],
                                       row["form_type"], row["filing_url"])
        groups[local_path.name].append(row)

    collisions = {name: rs for name, rs in groups.items()
                  if len({r["filing_url"] for r in rs}) > 1}

    print(f"Found {len(collisions)} accessions to resolve.\n")

    fixed, unresolved = 0, 0

    for filename, group_rows in collisions.items():
        sample_url = group_rows[0]["filing_url"]
        acc_match = re.search(r"/data/(\d+)/(\d{18})/", sample_url)
        if not acc_match:
            print(f"SKIP (couldn't parse cik/accession): {filename}")
            unresolved += 1
            continue

        cik, accession = acc_match.groups()
        form_type = group_rows[0]["form_type"]
        print(f"{filename}")
        print(f"  cik={cik} accession={accession} target_form_type={form_type}")

        docs = get_accession_index(cik, accession, user_agent)
        if not docs:
            unresolved += 1
            continue

        target_norm = normalize_form(form_type)
        match = None
        for doc_name, type_str in docs:
            if normalize_form(type_str) == target_norm:
                match = doc_name
                break

        if not match:
            print(f"    no document with Type matching '{form_type}' found. "
                  f"Available types: {[t for _, t in docs]}")
            unresolved += 1
            continue

        primary_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{match}"
        print(f"    primary document identified: {match}")

        resp = requests.get(primary_url, headers={"User-Agent": user_agent}, timeout=30)
        time.sleep(SEC_RATE_LIMIT_SECONDS)
        if resp.status_code == 200 and len(resp.content) > 0:
            dest_path = RAW_FILINGS_DIR / filename
            dest_path.write_bytes(resp.content)
            print(f"    OVERWROTE with primary document "
                  f"({len(resp.content):,} bytes)\n")
            fixed += 1
        else:
            print(f"    FAILED to fetch primary document "
                  f"(status={resp.status_code})\n")
            unresolved += 1

    print(f"\nDone. {fixed} resolved to primary document, "
          f"{unresolved} unresolved (kept whatever was already there).")


if __name__ == "__main__":
    run()
