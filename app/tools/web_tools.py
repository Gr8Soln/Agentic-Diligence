"""
Web research tools backed by the Firecrawl API.

Used by research-oriented agents (Company Researcher, Market Analyst,
Competitor Analyst, Risk Analyst) to gather live data from the web.

Each tool is decorated with ``@tool(credentials=["FIRECRAWL_API_KEY"])``
so AgentSpan resolves the API key from the environment at runtime.
"""

import os

from agentspan.agents import tool


# ── Constants ──────────────────────────────────────────────────────────────────
from app.config.settings import MAX_PAGE_CHARS


@tool(credentials=["FIRECRAWL_API_KEY"])
def search_web(query: str, limit: int = 5) -> list[dict]:
    """
    Search the web via Firecrawl and return a list of result snippets.

    Each result contains ``title``, ``url``, and ``description`` keys.
    Useful as a first pass to discover relevant pages before fetching
    any single source in depth.

    Parameters
    ----------
    query : str
        Search-engine-style query string.
    limit : int
        Maximum number of results to return (default 5).

    Returns
    -------
    list[dict]
        Each dict has ``title``, ``url``, and ``description``.
    """
    from firecrawl import Firecrawl

    fc = Firecrawl(api_key=os.environ["FIRECRAWL_API_KEY"])
    response = fc.search(query, limit=limit)

    return [
        {
            "title": r.title or "",
            "url": r.url or "",
            "description": r.description or "",
        }
        for r in (response.web or [])
    ]


@tool(credentials=["FIRECRAWL_API_KEY"])
def fetch_page(url: str) -> str:
    """
    Scrape a URL and return its content as markdown, truncated to
    *MAX_PAGE_CHARS* characters.

    Call this *after* ``search_web`` to get the full text of the most
    promising results. The caller (agent) is responsible for citing the
    URL in its output.

    Parameters
    ----------
    url : str
        Fully qualified URL to scrape.

    Returns
    -------
    str
        Markdown content (truncated) or an error message.
    """
    from firecrawl import Firecrawl

    fc = Firecrawl(api_key=os.environ["FIRECRAWL_API_KEY"])
    document = fc.scrape(url, formats=["markdown"])
    markdown = document.markdown or ""

    if markdown:
        return markdown[:MAX_PAGE_CHARS]

    return f"No content found at {url}."
