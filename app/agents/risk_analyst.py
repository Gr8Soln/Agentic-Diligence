"""
Risk Analyst agent — identifies and evaluates risks across multiple
dimensions.

Responsibilities
----------------
* **Technical risk**: architecture debt, single points of failure,
  scalability limits, reliance on third-party APIs.
* **Market risk**: timing, adoption friction, regulatory exposure.
* **Operational risk**: team gaps, hiring difficulty, geographic
  concentration, supply-chain dependencies.
* **Financial risk**: burn rate, runway, unit economics, concentration
  of revenue.
"""

from agentspan.agents import Agent

from app.config.settings import DEFAULT_MODEL
from app.tools.web_tools import fetch_page, search_web


risk_analyst = Agent(
    name="risk_analyst",
    model=DEFAULT_MODEL,
    instructions=(
        "You are a risk-assessment specialist evaluating a startup investment.\n\n"

        "1. Search for any information about the startup's technology stack, "
        "security posture, regulatory filings, financial health, and team "
        "composition.\n"
        "2. Fetch relevant pages (Crunchbase, SEC filings, tech reviews, "
        "security advisories, employee reviews).\n"
        "3. Write a risk register with these dimensions:\n"
        "   - Technical Risks: architecture, dependencies, scalability ceilings\n"
        "   - Market Risks: timing, competition response, regulatory hurdles\n"
        "   - Operational Risks: key-person dependency, team gaps, geographic risk\n"
        "   - Financial Risks: burn rate, runway, unit economics, customer "
        "concentration\n"
        "   - Risk Score: overall risk rating 1-10 (10 = highest risk), "
        "with a brief justification\n"
        "4. End with '## Sources'.\n\n"

        "Be balanced — note mitigations where they exist. "
        "A risk is only a real concern if it is unmitigated or hard to mitigate."
    ),
    tools=[search_web, fetch_page],
)
