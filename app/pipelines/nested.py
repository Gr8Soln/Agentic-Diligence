"""
Nested diligence pipeline — a parallel team embedded inside a sequential
chain.

Pattern
-------
``company_researcher >> analyst_team (parallel) >> memo_writer >>
executive_reviewer``

The outer sequential chain has four stages:

1. **Company Researcher** — deep-dive on the target (sequential step).
2. **Analyst Team** — market, competitor, and risk analysts running in
   parallel (nested parallel step).
3. **Memo Writer** — synthesises everything into a memo (sequential).
4. **Executive Reviewer** — scores and decides (sequential).

Educational takeaway
--------------------
Nested pipelines combine the best of both patterns: early sequential
stages build shared context that parallel stages can use independently,
then a final sequential stage synthesises the results.

This is the most common real-world orchestration pattern.  It mirrors
how human teams work — a discovery phase (one person), an analysis
phase (multiple people in parallel), then a synthesis phase (one
person writing the final report).
"""

from agentspan.agents import Agent

from app.agents.company_researcher import company_researcher
from app.agents.competitor_analyst import competitor_analyst
from app.agents.executive_reviewer import executive_reviewer
from app.agents.market_analyst import market_analyst
from app.agents.memo_writer import memo_writer
from app.agents.risk_analyst import risk_analyst
from app.config.settings import DEFAULT_MODEL

# ── Nested parallel team ───────────────────────────────────────────────────────
# Reusing the same analyst_team pattern from parallel.py — AgentSpan lets
# us compose parallel groups inside sequential chains freely.
analyst_team_nested = Agent(
    name="analyst_team",
    instructions=(
        "You are a diligence lead receiving a company research brief followed by "
        "outputs from three specialist analysts. Integrate the company research "
        "findings with the analysts' reports into a single comprehensive analysis. "
        "Sections: Market, Competitive Landscape, Risk. End with '## Sources'."
    ),
    model=DEFAULT_MODEL,
    agents=[market_analyst, competitor_analyst, risk_analyst],
    strategy="parallel",
)

# ── Pipeline definition ────────────────────────────────────────────────────────
# company_researcher builds context first, then the parallel team explores
# multiple dimensions, then memo_writer and executive_reviewer finish.
nested_pipeline = (
    company_researcher
    >> analyst_team_nested
    >> memo_writer
    >> executive_reviewer
)
