"""
Module 4 & 11 — Comparable Companies Database + Valuation Benchmarking

Module 4: maintains a reference table of comparable public fintech
companies (market cap, EV, revenue, EBITDA, margins, multiples) and
recommends comps for a given acquisition based on subsector/size/growth
similarity.

Module 11: given manual inputs for a hypothetical company (revenue,
growth, margins, industry, buyer type), estimates an expected valuation
range by regressing against the precedent transaction database.
"""

from dataclasses import dataclass
from typing import Optional

COMPARABLE_FINTECH_UNIVERSE = [
    # Seed list of tickers to track as comps — extend as needed.
    "PYPL", "SQ", "ADYEY", "FIS", "FISV", "GPN", "MA", "V", "TOST", "AFRM",
]


@dataclass
class ComparableCompany:
    ticker: str
    company: Optional[str] = None
    market_cap: Optional[float] = None
    enterprise_value: Optional[float] = None
    revenue: Optional[float] = None
    ebitda: Optional[float] = None
    ebit: Optional[float] = None
    net_income: Optional[float] = None
    revenue_growth_pct: Optional[float] = None
    ebitda_margin_pct: Optional[float] = None
    ev_revenue: Optional[float] = None
    ev_ebitda: Optional[float] = None
    pe: Optional[float] = None
    industry: Optional[str] = None
    subsector: Optional[str] = None
    country: Optional[str] = None


def refresh_comparable_universe(tickers: list[str] = COMPARABLE_FINTECH_UNIVERSE,
                                 user_agent: str = "") -> list[ComparableCompany]:
    """
    Pulls current financials for each ticker (via SEC EDGAR XBRL companyfacts
    keyed by ticker -> CIK lookup) and computes trading multiples.

    TODO: implement.
    """
    raise NotImplementedError


def recommend_comparables(target_industry: str, target_subsector: str,
                           target_revenue: float, n: int = 6) -> list[ComparableCompany]:
    """
    Ranks the comparable universe by similarity (subsector match, then
    revenue-size proximity) and returns the top-n comps for a given deal.

    TODO: implement.
    """
    raise NotImplementedError


@dataclass
class ValuationEstimate:
    expected_ev: Optional[float] = None
    expected_ev_revenue: Optional[float] = None
    expected_ev_ebitda: Optional[float] = None
    expected_premium_pct: Optional[float] = None
    comparable_transactions: list = None
    valuation_range_low: Optional[float] = None
    valuation_range_high: Optional[float] = None


def benchmark_valuation(revenue: float, growth_pct: float, ebitda_margin_pct: float,
                         industry: str, buyer_type: str) -> ValuationEstimate:
    """
    Module 11 entry point. Uses the fitted regression model from
    regression.py (premium ~ growth + margin + buyer_type + ...) plus the
    comparable transaction set to produce an expected valuation range.

    TODO: implement — depends on regression.load_fitted_model().
    """
    raise NotImplementedError


if __name__ == "__main__":
    print("valuation.py — comparable companies + benchmarking module")
