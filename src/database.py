"""
Module 6 — Database

Normalized SQLite schema for the platform. All other modules read/write
through this file rather than touching sqlite3 directly, so the schema
stays the single source of truth.
"""

import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "deals.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS deals (
    deal_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    acquirer            TEXT NOT NULL,
    target              TEXT NOT NULL,
    announcement_date   TEXT,
    close_date          TEXT,
    deal_value          REAL,
    enterprise_value    REAL,
    premium_pct         REAL,
    buyer_type          TEXT,          -- strategic / financial
    industry            TEXT,
    subsector           TEXT,
    filing_url          TEXT,
    form_type           TEXT,
    deal_status         TEXT,          -- announced / completed / terminated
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
    consideration_type  TEXT,          -- cash / stock / mixed
    target_public       INTEGER        -- 0/1 boolean
);

CREATE TABLE IF NOT EXISTS ai_insights (
    insight_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    deal_id                 INTEGER NOT NULL REFERENCES deals(deal_id),
    deal_rationale           TEXT,
    strategic_objectives     TEXT,     -- JSON array as text
    revenue_synergies        TEXT,
    cost_synergies           TEXT,
    technology_synergies     TEXT,
    competitive_landscape    TEXT,
    integration_risks        TEXT,     -- JSON array as text
    board_concerns           TEXT,     -- JSON array as text
    regulatory_risks         TEXT,     -- JSON array as text
    antitrust_concerns       TEXT,
    negotiation_timeline_summary TEXT,
    number_of_bidders        INTEGER,
    initial_offer            REAL,
    final_offer              REAL,
    price_negotiation_summary TEXT,
    alternative_bidders      TEXT,     -- JSON array as text
    management_motivations   TEXT,
    key_quotes                TEXT     -- JSON array as text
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
    """Context-managed sqlite3 connection with foreign keys enabled."""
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
    """Creates all tables/indexes if they do not already exist."""
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)


def insert_deal(conn, deal: dict) -> int:
    """TODO: implement parameterized INSERT into deals, return deal_id."""
    raise NotImplementedError


def insert_financials(conn, financials: dict) -> int:
    """TODO: implement parameterized INSERT into financials."""
    raise NotImplementedError


def insert_ai_insights(conn, insights: dict) -> int:
    """TODO: implement parameterized INSERT into ai_insights (JSON-encode list fields)."""
    raise NotImplementedError


def query_deals(conn, filters: dict) -> list[sqlite3.Row]:
    """
    TODO: implement dynamic WHERE-clause construction from a filters dict
    for Module 8 (search engine): acquirer, target, industry, subsector,
    deal_size range, premium range, year, growth, margin, buyer_type,
    consideration_type, geography.
    """
    raise NotImplementedError


def run_readonly_sql(conn, sql: str) -> list[sqlite3.Row]:
    """
    Executes an LLM-generated SQL query (Module 9) after validating it is
    a single read-only SELECT statement. Raises on anything else.

    TODO: implement validation (reject INSERT/UPDATE/DELETE/DROP/ATTACH/etc.)
    """
    raise NotImplementedError


if __name__ == "__main__":
    init_db()
    print(f"Initialized database at {DB_PATH}")
