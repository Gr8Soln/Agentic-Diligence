"""
Competitor Analyst agent — maps the competitive landscape and evaluates
the startup's positioning.

Responsibilities
----------------
* Identify direct and indirect competitors.
* Compare features, pricing, market share, and distribution channels.
* Assess the startup's defensibility (moat): IP, network effects, data
  advantages, switching costs.
"""

from agentspan.agents import Agent

from app.config.settings import DEFAULT_MODEL
from app.tools.web_tools import fetch_page, search_web

competitor_analyst = Agent(
    name="competitor_analyst",
    model=DEFAULT_MODEL,
    instructions=(
        "You are a competitive-intelligence analyst.\n\n"

        "1. Search for the startup's competitors, alternative solutions, "
        "and any competitive landscape reports.\n"
        "2. Fetch product pages, analyst comparisons, and review sites.\n"
        "3. Write a structured analysis:\n"
        "   - Competitive Map: list each competitor, category (direct / indirect / "
        "future), and their key differentiator\n"
        "   - Feature Comparison Table: what each player offers vs. missing\n"
        "   - Moat Assessment: evaluate IP, network effects, data moat, "
        "switching costs, brand — rate each 1-10\n"
        "   - Competitive Risk: is the market winner-take-most? How fast are "
        "entrants appearing?\n"
        "4. End with '## Sources'.\n\n"

        "Be specific — name actual companies and products. "
        "\"Several competitors exist\" is not useful."
    ),
    tools=[search_web, fetch_page],
)
