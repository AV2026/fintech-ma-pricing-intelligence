"""
Quick read-only inspection of deals.db — run any time you want to see
what's actually in the database.
"""

import database

with database.get_connection() as conn:
    rows = conn.execute(
        "SELECT deal_id, acquirer, target, form_type, match_tier, announcement_date "
        "FROM deals ORDER BY deal_id"
    ).fetchall()

print(f"Total rows: {len(rows)}\n")
for r in rows:
    print(dict(r))