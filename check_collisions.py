"""
Diagnostic: for every deal row, compute what local filename
build_local_path() would produce, group rows by that filename, and
report any group where more than one DISTINCT filing_url maps to the
same local filename. Those are real collisions (different documents
being collapsed onto one file) as opposed to harmless true duplicates
(identical filing_url appearing more than once).
"""

from collections import defaultdict

from src import database
from src.filing_downloader import build_local_path

with database.get_connection() as conn:
    rows = conn.execute(
        "SELECT acquirer, target, form_type, filing_url FROM deals "
        "WHERE filing_url IS NOT NULL"
    ).fetchall()

groups = defaultdict(set)
row_map = defaultdict(list)

for row in rows:
    local_path = build_local_path(row["acquirer"], row["target"],
                                   row["form_type"], row["filing_url"])
    groups[local_path.name].add(row["filing_url"])
    row_map[local_path.name].append(row["filing_url"])

real_collisions = {name: urls for name, urls in groups.items() if len(urls) > 1}

print(f"Total deal rows: {len(rows)}")
print(f"Unique local filenames: {len(groups)}")
print(f"Filenames with >1 DISTINCT filing_url (real collisions): {len(real_collisions)}")
print()

for name, urls in real_collisions.items():
    print(f"COLLISION: {name}")
    for u in urls:
        print(f"   - {u}")
    print()

if not real_collisions:
    print("No real collisions found — all repeated filenames share the "
          "exact same filing_url (harmless true duplicates).")
