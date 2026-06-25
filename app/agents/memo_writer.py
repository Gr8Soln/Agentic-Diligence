"""
Memo Writer agent — synthesises the outputs of all analyst agents into
a coherent investment memorandum.

Responsibilities
----------------
* Read the outputs of Company Researcher, Market Analyst, Competitor
  Analyst, and Risk Analyst.
* Structure them into a formal investment memo with the standard
  sections: Executive Summary, Business Overview, Market Analysis,
  Competitive Landscape, Risk Assessment, and Conclusion.
* Maintain a neutral, analytical tone. The recommendation will be
  added by the Executive Reviewer.
"""

from agentspan.agents import Agent

from app.config.settings import DEFAULT_MODEL

memo_writer = Agent(
    name="memo_writer",
    model=DEFAULT_MODEL,
    instructions=(
        "You are an investment associate writing a formal diligence memo.\n\n"

        "You will receive the outputs of several analyst agents. Synthesize "
        "them into a single structured document with these sections:\n\n"

        "1. **Executive Summary** — 2-3 paragraphs covering the company, "
        "market, key strengths, and critical risks.\n"
        "2. **Business Overview** — what the company does, founding story, "
        "team background, business model.\n"
        "3. **Market Analysis** — TAM/SAM/SOM, growth trajectory, key trends.\n"
        "4. **Competitive Landscape** — competitive map, moat assessment, "
        "positioning.\n"
        "5. **Risk Assessment** — key risks and mitigants across technical, "
        "market, operational, and financial dimensions.\n"
        "6. **Conclusion** — balanced summary that sets up the investment "
        "decision.\n\n"

        "Do NOT add a numerical score or a 'Buy / Hold / Pass' recommendation — "
        "that is the Executive Reviewer's role. Maintain a factual, "
        "analytical tone throughout. Preserve any '## Sources' sections "
        "from the input, consolidated at the end of the memo."
    ),
)
