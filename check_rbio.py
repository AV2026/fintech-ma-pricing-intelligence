import requests
import os
from src import database

with database.get_connection() as conn:
    row = conn.execute(
        "SELECT acquirer, target, filing_url FROM deals WHERE acquirer LIKE '%RBIO%'"
    ).fetchone()

print("Row:", dict(row))
url = row["filing_url"]
user_agent = os.environ.get("SEC_USER_AGENT", "")
r = requests.get(url, headers={"User-Agent": user_agent})
print(r.status_code, len(r.content), r.headers.get("Content-Type"))
