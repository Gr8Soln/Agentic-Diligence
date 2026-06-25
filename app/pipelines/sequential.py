"""
Sequential diligence pipeline — each agent runs in strict order.

Pattern
-------
``company_researcher >> market_analyst >> competitor_analyst >> risk_analyst >>
memo_writer >> executive_reviewer``

Every agent receives the *full output* of the previous agent as its
input.  This creates a deepening analysis: each stage refines and
adds to the work of the one before it.

Educational takeaway
--------------------
Sequential pipelines are the simplest multi-agent pattern to reason
about and debug.  They shine when later agents *depend on* the output
of earlier ones (e.g., you cannot analyse competitors before you know
who the company is).  The tradeoff is wall-clock time — total latency
is the sum of every agent's runtime.
"""

from agentspan.agents import Agent

from app.agents.company_researcher import company_researcher
from app.agents.competitor_analyst import competitor_analyst
from app.agents.executive_reviewer import executive_reviewer
from app.agents.market_analyst import market_analyst
from app.agents.memo_writer import memo_writer
from app.agents.risk_analyst import risk_analyst

# ── Pipeline definition ────────────────────────────────────────────────────────
# The >> operator chains agents left-to-right.  AgentSpan passes the
# previous agent's output as the next agent's input automatically.
sequential_pipeline = (
    company_researcher
    >> market_analyst
    >> competitor_analyst
    >> risk_analyst
    >> memo_writer
    >> executive_reviewer
)
