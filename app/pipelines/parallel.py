"""
Parallel diligence pipeline — analyst agents run concurrently, then
results are synthesised and reviewed.

Pattern
-------
An ``analyst_team`` groups three agents (market, competitor, risk) that
run in parallel, followed by the memo writer and executive reviewer
sequentially::

    analyst_team (parallel)
        ├── market_analyst
        ├── competitor_analyst
        └── risk_analyst
    >> memo_writer
    >> executive_reviewer

Educational takeaway
--------------------
Parallel execution reduces wall-clock time when agents are independent
of each other.  The team agent's ``strategy="parallel"`` tells AgentSpan
to dispatch all sub-agents concurrently and collect their outputs.  The
synthesis instruction on the team agent merges the results into one
coherent brief before passing them downstream.

The tradeoff: parallel agents cannot read each other's output, so they
may produce redundant or contradictory findings.  A strong synthesis
prompt is critical.
"""

from agentspan.agents import Agent

from app.agents.competitor_analyst import competitor_analyst
from app.agents.executive_reviewer import executive_reviewer
from app.agents.market_analyst import market_analyst
from app.agents.memo_writer import memo_writer
from app.agents.risk_analyst import risk_analyst
from app.config.settings import DEFAULT_MODEL

# ── Parallel team ──────────────────────────────────────────────────────────────
# An Agent with `agents=…` and `strategy="parallel"` acts as a
# orchestrator: it fans the input out to every sub-agent simultaneously,
# then invokes its own instruction on the collected outputs to produce a
# synthesis.
analyst_team = Agent(
    name="analyst_team",
    instructions=(
        "You are a diligence lead synthesising reports from three specialist analysts. "
        "Read their outputs and produce a single cohesive analysis with sections for "
        "Market, Competitive Landscape, and Risk. Identify cross-cutting themes and "
        "resolve any contradictions you spot. End with '## Sources' that consolidates "
        "all cited URLs from the individual analyst reports."
    ),
    model=DEFAULT_MODEL,
    agents=[market_analyst, competitor_analyst, risk_analyst],
    strategy="parallel",
)

# ── Pipeline definition ────────────────────────────────────────────────────────
parallel_pipeline = analyst_team >> memo_writer >> executive_reviewer
