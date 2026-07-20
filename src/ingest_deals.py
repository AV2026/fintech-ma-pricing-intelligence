"""
Ties Module 1 (edgar_search.py) to Module 6 (database.py): runs discovery
and writes every candidate into deals.db, skipping ones already stored.

Run: python src/ingest_deals.py
"""

import os
from datetime import date

import database
import edgar_search


def run(start_date: date, end_date: date, max_results_per_query: int = 10) -> None:
    user_agent = os.environ.get("SEC_USER_AGENT", "")

    print(f"Discovering fintech deals from {start_date} to {end_date}...")
    candidates = edgar_search.discover_fintech_deals(
        start_date=start_date,
        end_date=end_date,
        user_agent=user_agent,
        max_results_per_query=max_results_per_query,
    )
    print(f"Discovered {len(candidates)} candidates. Writing to database...")

    database.init_db()
    inserted = 0
    skipped = 0

    with database.get_connection() as conn:
        before = database.count_deals(conn)
        for c in candidates:
            if not c.filing_url:
                skipped += 1
                continue
            deal_dict = {
                "acquirer": c.acquirer,
                "target": c.target,
                "announcement_date": c.announcement_date,
                "filing_url": c.filing_url,
                "form_type": c.form_type,
                "deal_status": c.deal_status,
                "match_tier": c.match_tier,
            }
            deal_id = database.insert_deal(conn, deal_dict)
            if deal_id != -1:
                inserted += 1
        after = database.count_deals(conn)

    print(f"Done. {after - before} new rows added this run "
          f"(total in database: {after}). {skipped} candidates skipped "
          f"(missing filing_url).")


if __name__ == "__main__":
    run(start_date=date(2024, 1, 1), end_date=date.today())