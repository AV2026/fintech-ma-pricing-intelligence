"""
Module 6 — Database

Normalized SQLite schema. All other modules read/write through this
file rather than touching sqlite3 directly.
"""

import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "deals.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS deals (
    deal_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    acquirer            TEXT NOT NULL,
    target              TEXT,
    announcement_date   TEXT,
    close_date          TEXT,
    deal_value          REAL,
    enterprise_value    REAL,
    premium_pct         REAL,
    buyer_type          TEXT,
    industry            TEXT,
    subsector           TEXT,
    filing_url          TEXT UNIQUE,
    form_type           TEXT,
    deal_status         TEXT,
    match_tier          TEXT,
    created_at          TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS financials (
    financial_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    deal_id             INTEGER NOT NULL REFERENCES deals(deal_id),
    revenue             REAL,
    ebitda              REAL,
    ebit                REAL,
    net_income          REAL,
    cash                REAL,
    debt                REAL,
    shares_outstanding  REAL,
    revenue_growth_pct  REAL,
    ebitda_margin_pct   REAL,
    ev_revenue          REAL,
    ev_ebitda           REAL,
    debt_ebitda         REAL,
    net_debt            REAL,
    consideration_type  TEXT,
    target_public       INTEGER
);

CREATE TABLE IF NOT EXISTS ai_insights (
    insight_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    deal_id                 INTEGER NOT NULL REFERENCES deals(deal_id),
    deal_rationale           TEXT,
    strategic_objectives     TEXT,
    revenue_synergies        TEXT,
    cost_synergies           TEXT,
    technology_synergies     TEXT,
    competitive_landscape    TEXT,
    integration_risks        TEXT,
    board_concerns           TEXT,
    regulatory_risks         TEXT,
    antitrust_concerns       TEXT,
    negotiation_timeline_summary TEXT,
    number_of_bidders        INTEGER,
    initial_offer            REAL,
    final_offer              REAL,
    price_negotiation_summary TEXT,
    alternative_bidders      TEXT,
    management_motivations   TEXT,
    key_quotes                TEXT
);

CREATE TABLE IF NOT EXISTS timeline (
    event_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    deal_id      INTEGER NOT NULL REFERENCES deals(deal_id),
    event_date   TEXT,
    event        TEXT,
    description  TEXT
);

CREATE TABLE IF NOT EXISTS comparable_companies (
    comp_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker              TEXT UNIQUE,
    company             TEXT,
    market_cap          REAL,
    enterprise_value    REAL,
    revenue             REAL,
    ebitda              REAL,
    ebit                REAL,
    net_income          REAL,
    revenue_growth_pct  REAL,
    ebitda_margin_pct   REAL,
    ev_revenue          REAL,
    ev_ebitda           REAL,
    pe                  REAL,
    industry            TEXT,
    subsector           TEXT,
    country             TEXT,
    updated_at          TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_deals_industry ON deals(industry);
CREATE INDEX IF NOT EXISTS idx_deals_announcement_date ON deals(announcement_date);
CREATE INDEX IF NOT EXISTS idx_financials_deal_id ON financials(deal_id);
CREATE INDEX IF NOT EXISTS idx_ai_insights_deal_id ON ai_insights(deal_id);
CREATE INDEX IF NOT EXISTS idx_timeline_deal_id ON timeline(deal_id);
"""


@contextmanager
def get_connection(db_path: Path = DB_PATH):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)


def insert_deal(conn, deal: dict) -> int:
    """
    Inserts one deal row. Idempotent on filing_url: if a deal with the
    same filing_url already exists, returns its existing deal_id instead
    of inserting a duplicate (safe to re-run discovery repeatedly).
    """
    columns = ["acquirer", "target", "announcement_date", "filing_url",
               "form_type", "deal_status", "match_tier"]
    values = tuple(deal.get(c) for c in columns)
    placeholders = ", ".join("?" for _ in columns)
    col_list = ", ".join(columns)

    cur = conn.execute(
        f"INSERT OR IGNORE INTO deals ({col_list}) VALUES ({placeholders})",
        values,
    )
    if cur.rowcount == 0:
        existing = conn.execute(
            "SELECT deal_id FROM deals WHERE filing_url = ?",
            (deal.get("filing_url"),),
        ).fetchone()
        return existing["deal_id"] if existing else -1
    return cur.lastrowid


def count_deals(conn) -> int:
    return conn.execute("SELECT COUNT(*) AS c FROM deals").fetchone()["c"]


def insert_financials(conn, financials: dict) -> int:
    """TODO: implement once financial_extractor.py is built."""
    raise NotImplementedError


def insert_ai_insights(conn, insights: dict) -> int:
    """TODO: implement once ai_extractor.py is built."""
    raise NotImplementedError


def query_deals(conn, filters: dict) -> list[sqlite3.Row]:
    """TODO: implement dynamic filtering for the Module 8 search engine."""
    raise NotImplementedError


def run_readonly_sql(conn, sql: str) -> list[sqlite3.Row]:
    """TODO: implement read-only validation for Module 9 NL->SQL search."""
    raise NotImplementedError


if __name__ == "__main__":
    init_db()
    print(f"Initialized database at {DB_PATH}")