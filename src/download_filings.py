"""
Ad hoc runner: pulls every deal row from deals.db and downloads its
filing via filing_downloader.py. Not part of the original 21-module
spec — glue script, same pattern as ingest_deals.py / check_db.py.
"""

import os

from src import database
from src import filing_downloader


def run():
    user_agent = os.environ.get("SEC_USER_AGENT", "")
    with database.get_connection() as conn:
        rows = conn.execute(
            "SELECT acquirer, target, form_type, filing_url FROM deals "
            "WHERE filing_url IS NOT NULL"
        ).fetchall()

    print(f"Found {len(rows)} deals with a filing_url to download.")
    filing_downloader.download_all(rows, user_agent)


if __name__ == "__main__":
    run()