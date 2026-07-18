# Fintech M&A Pricing Intelligence Platform

An AI-powered investment banking research tool that automates fintech
precedent transaction analysis using only publicly available SEC
filings — sourcing deals, extracting financials, summarizing
qualitative deal context with Claude, running regression analysis on
premium drivers, and presenting everything through an interactive
Streamlit dashboard.

## Status

🚧 Scaffold stage. All 21 modules from the project spec are stubbed
out with docstrings, data structures, and `TODO`s. `src/database.py`
has a working schema and `init_db()` — everything else raises
`NotImplementedError` until built out.

## Architecture

```
edgar_search.py ─┐
                  ├─> filing_downloader.py ─> filing_parser.py ─┐
                  │                                              ├─> database.py (deals.db)
                  ├─> financial_extractor.py ────────────────────┤
                  └─> ai_extractor.py ─────────────────────────┘
                                                                  │
                                        regression.py <───────────┤
                                        valuation.py  <───────────┤
                                        report_generator.py <─────┤
                                                                  │
                                              dashboard.py (Streamlit) <── app.py
                                                                  │
                                              scheduler.py (daily cron) ──┘
```

## Project Structure

```
fintech-ma-pricing-intelligence/
├── data/
│   ├── raw_filings/         # downloaded SEC filings (gitignored)
│   └── processed/           # cleaned/parsed intermediate output
├── database/
│   └── deals.db             # SQLite database (created by database.init_db)
├── src/
│   ├── edgar_search.py          # Module 1  — deal discovery
│   ├── filing_downloader.py     # Module 1  — filing archiving
│   ├── filing_parser.py         # Module 2  — section extraction
│   ├── financial_extractor.py   # Module 3  — financial metrics + multiples
│   ├── valuation.py             # Module 4, 11 — comps + valuation benchmarking
│   ├── ai_extractor.py          # Module 5, 9 — Claude-powered extraction + NL search
│   ├── database.py              # Module 6  — SQLite schema and access layer
│   ├── regression.py            # Module 12 — premium driver OLS regression
│   ├── dashboard.py             # Module 7, 8, 13, 14 — Streamlit app
│   ├── report_generator.py      # Module 19 — PDF report generation
│   └── scheduler.py             # Module 20 — daily automated pipeline
├── outputs/                 # CSVs, regression results, generated PDFs
├── app.py                   # Streamlit entry point
├── config.py                 # env-based configuration
├── requirements.txt
└── README.md
```

## Module → Spec Mapping

| Module | File(s) | Status |
|---|---|---|
| 1. SEC EDGAR Deal Discovery | `edgar_search.py`, `filing_downloader.py` | stub |
| 2. Filing Parsing | `filing_parser.py` | stub |
| 3. Financial Data Extraction | `financial_extractor.py` | stub |
| 4. Comparable Companies Database | `valuation.py` | stub |
| 5. AI Filing Analysis | `ai_extractor.py` | stub |
| 6. Database | `database.py` | **schema implemented** |
| 7. Interactive Dashboard | `dashboard.py`, `app.py` | stub |
| 8. Search Engine | `database.query_deals`, `dashboard.render_precedent_transactions` | stub |
| 9. Natural Language Search | `ai_extractor.natural_language_to_sql` | stub |
| 10. Acquisition Similarity Engine | `valuation.py` (extend) | not yet stubbed — add on |
| 11. Valuation Benchmarking | `valuation.benchmark_valuation` | stub |
| 12. Regression Analysis | `regression.py` | stub |
| 13. Market Analysis | `dashboard.render_market_statistics` | stub |
| 14. Timeline Visualization | `dashboard.render_deal_details`, `database` timeline table | stub |
| 15. AI Risk Analysis | `ai_extractor.py` (extend) | not yet stubbed — add on |
| 16. Synergy Analysis | `ai_extractor.py` (extend) | not yet stubbed — add on |
| 17. Market Reaction | not yet stubbed — add on | — |
| 18. DCF Cross-Check | not yet stubbed — add on | — |
| 19. Automated Report Generator | `report_generator.py` | stub |
| 20. Live Updates | `scheduler.py` | stub |
| 21. Portfolio Features | this README + docs to expand | ongoing |

Modules 10, 15, 16, 17, 18 don't have dedicated files yet — the spec
groups them logically with `valuation.py` and `ai_extractor.py`. Once
the core pipeline (1→2→3→5→6) is working end-to-end, split those out
into their own files if they grow large.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export SEC_USER_AGENT="Your Name your.email@example.com"
export ANTHROPIC_API_KEY="sk-ant-..."

python src/database.py     # creates database/deals.db with schema
streamlit run app.py       # launches dashboard (mostly empty until modules are built)
```

## Build Order (Recommended)

1. `database.py` schema (done) → `edgar_search.py` → `filing_downloader.py`
2. `filing_parser.py` → `financial_extractor.py` → write to DB
3. `ai_extractor.py` insights extraction → write to DB
4. `dashboard.py` Home + Precedent Transactions pages (read-only views first)
5. `regression.py` once there's enough data in the DB to fit a model
6. `valuation.py` comps + benchmarking
7. `report_generator.py`, `scheduler.py`, remaining dashboard pages
8. Stretch modules (10, 15–18) and Module 21 portfolio polish

## Data Source Notes

- SEC EDGAR requires a descriptive `User-Agent` header on every request
  (name + email) — set via `SEC_USER_AGENT`, enforced in `config.py`.
- Full-text search only covers filings from 2001 onward and is rate
  limited; batch queries by date range.
- XBRL `companyfacts` data is only available for filers that submit
  XBRL — private targets in an S-4 acquired-company section usually
  will not have it, so `financial_extractor.py` falls back to
  text-based extraction from the "Selected Financial Data" section.

## License

Personal portfolio project — not for redistribution of any archived
SEC filing content beyond what SEC EDGAR already makes public.
