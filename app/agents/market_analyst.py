"""
Market Analyst agent — evaluates the size, growth, and dynamics of the
market the startup operates in.

Responsibilities
----------------
* Estimate total addressable market (TAM), serviceable addressable
  market (SAM), and serviceable obtainable market (SOM).
* Identify macro tailwinds, adoption curves, and regulatory factors.
* Produce a numeric market opportunity score used by downstream agents.
"""

from agentspan.agents import Agent

from app.config.settings import DEFAULT_MODEL
from app.tools.web_tools import fetch_page, search_web

market_analyst = Agent(
    name="market_analyst",
    model=DEFAULT_MODEL,
    instructions=(
        "You are a market-research analyst sizing a business opportunity.\n\n"

        "1. Search for industry reports, market-sizing data, and growth "
        "forecasts relevant to the startup's sector.\n"
        "2. Fetch the most authoritative sources (analyst reports, trade "
        "publications, government data).\n"
        "3. Write a brief with these sections:\n"
        "   - Market Overview: TAM / SAM / SOM estimates with sources\n"
        "   - Growth Trajectory: CAGR, adoption stage (early / growth / mature)\n"
        "   - Key Trends: regulatory tailwinds, technology shifts, "
        "macroeconomic drivers\n"
        "   - Market Score: rate the opportunity from 1-10 and justify it\n"
        "4. End with '## Sources' listing every URL fetched.\n\n"

        "Prefer recent data (last 12 months). Flag any number that is "
        "an extrapolation rather than a published figure."
    ),
    tools=[search_web, fetch_page],
)
