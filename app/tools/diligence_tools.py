"""
Financial and analytical tools for the diligence pipeline.

These are stateless computation tools — they don't call external APIs
but provide structured calculations that guide the Executive Reviewer's
investment decision.
"""

import math

from agentspan.agents import tool

from app.config.settings import MAX_SCORE, SCORE_WEIGHTS


@tool
def weighted_score(scores: dict[str, float]) -> dict:
    """
    Compute a weighted final score from dimension-level scores.

    Each dimension is weighted according to ``SCORE_WEIGHTS`` in settings.
    Dimensions not present in the weights dict are ignored.

    Parameters
    ----------
    scores : dict[str, float]
        Mapping of dimension -> raw score (0-10), e.g.
        ``{"team": 8.0, "market": 7.5, "product": 6.0}``.

    Returns
    -------
    dict
        ``{"weighted_total": float, "breakdown": dict[str, float]}``
    """
    weighted = {}
    total = 0.0

    for dimension, weight in SCORE_WEIGHTS.items():
        raw = scores.get(dimension, 0.0)
        clamped = max(0.0, min(raw, MAX_SCORE))
        weighted[dimension] = round(clamped * weight, 2)
        total += weighted[dimension]

    return {
        "weighted_total": round(total, 2),
        "breakdown": weighted,
    }


@tool
def tcv_estimate(
    arr_m: float,
    growth_pct: float,
    gross_margin_pct: float,
    years: int = 5,
) -> dict:
    """
    Rough total-enterprise-value estimate using a simple DCF-like model.

    **This is an educational approximation**, not financial advice.
    It projects revenue at the given growth rate (decaying linearly to
    half the initial rate by year *years*), applies gross margin, and
    capitalises at 10× trailing EBITDA.

    Parameters
    ----------
    arr_m : float
        Annual recurring revenue in $M.
    growth_pct : float
        Current YoY growth rate (e.g. 40 for 40 %).
    gross_margin_pct : float
        Gross margin percentage (e.g. 70 for 70 %).
    years : int
        Projection horizon in years (default 5).

    Returns
    -------
    dict
        Projected financial summary with yearly breakdown and TCV.
    """
    years = min(years, 10)  # sanity clamp
    projection = []
    revenue = arr_m

    for y in range(1, years + 1):
        # Decaying growth: linear taper to half the initial rate.
        decay = 1.0 - (0.5 * (y - 1) / max(years - 1, 1))
        effective_growth = growth_pct * decay
        revenue *= 1.0 + effective_growth / 100.0
        gross_profit = revenue * (gross_margin_pct / 100.0)
        projection.append({
            "year": y,
            "revenue_m": round(revenue, 2),
            "gross_profit_m": round(gross_profit, 2),
        })

    terminal_ebitda = projection[-1]["gross_profit_m"] * 0.6  # 60 % ops margin
    tcv = terminal_ebitda * 10.0

    return {
        "tcv_estimate_m": round(tcv, 2),
        "years_projected": years,
        "yearly": projection,
    }


@tool
def market_score(total_addressable_m: float, growth_rate_pct: float) -> float:
    """
    Score a market opportunity on a 0-10 scale.

    Uses a log-linear heuristic: markets below $50 M TAM score low,
    markets above $1 B TAM with >15 % growth score near 10.

    Parameters
    ----------
    total_addressable_m : float
        TAM in $M.
    growth_rate_pct : float
        Projected CAGR percentage.

    Returns
    -------
    float
        Normalised score between 0 and 10.
    """
    tam_norm = min(1.0, math.log2(max(1.0, total_addressable_m)) / 10.0)
    growth_norm = min(1.0, growth_rate_pct / 30.0)
    score = (tam_norm * 0.5 + growth_norm * 0.5) * 10.0
    return round(min(score, MAX_SCORE), 1)
