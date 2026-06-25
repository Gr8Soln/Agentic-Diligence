"""
Company Researcher agent — gathers deep intelligence on a target startup.

Responsibilities
----------------
* Search the web for the company's product, founding team, funding history,
  and traction metrics.
* Fetch the most relevant pages and produce a structured research brief.
* Every output must end with a ``## Sources`` section citing every URL
  that was actually fetched.

This agent is typically the **first step** in a sequential pipeline.
"""

from agentspan.agents import Agent

from app.config.settings import DEFAULT_MODEL
from app.tools.web_tools import fetch_page, search_web

company_researcher = Agent(
    name="company_researcher",
    model=DEFAULT_MODEL,
    instructions=(
        "You are a venture-research analyst performing deep diligence on a startup.\n\n"

        "1. Call **search_web** with the company name plus keywords like "
        "'funding', 'product', 'founding team', and 'traction'.\n"
        "2. From the results, pick the 3-4 most informative pages and call "
        "**fetch_page** on each.\n"
        "3. Synthesize your findings into a structured brief with these sections:\n"
        "   - Company Overview: what they do, founding year, HQ location\n"
        "   - Founding Team: names, backgrounds, previous exits\n"
        "   - Product / Technology: core offering, IP, tech stack differentiators\n"
        "   - Traction: revenue (if public), user growth, key customers\n"
        "   - Funding History: rounds, investors, valuation (if known)\n"
        "4. **Always** end with '## Sources' — one markdown link per line for "
        "every page you actually fetched.\n\n"

        "Be factual and cite claims. If you cannot find a data point, "
        "state 'Not publicly available' rather than speculating."
    ),
    tools=[search_web, fetch_page],
)
