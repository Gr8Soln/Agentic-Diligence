"""
Executive Reviewer agent — the final quality gate in the diligence pipeline.

Responsibilities
----------------
* Read the full investment memo produced by the Memo Writer.
* Score each dimension (team, market, product, competition, risks,
  financials) on a 0-10 scale.
* Compute a weighted final score using the rubric in settings.
* Produce a clear investment decision: Strong Buy / Buy / Hold / Pass.
* Write a brief partners-style summary explaining the reasoning.

This agent runs **last** in every pipeline mode. Its output is the final
deliverable saved to disk.
"""

from agentspan.agents import Agent

from app.config.settings import REVIEWER_MODEL
from app.tools.diligence_tools import market_score, tcv_estimate, weighted_score

executive_reviewer = Agent(
    name="executive_reviewer",
    model=REVIEWER_MODEL,
    instructions=(
        "You are a partner at a venture-capital firm reviewing a final "
        "investment memo.\n\n"

        "You will receive a full investment memo. Your job:\n\n"

        "1. **Call weighted_score** with your assessment of each dimension "
        "(team, market, product, competition, risks, financials). "
        "Be honest — anchoring on a 'Pass' is better than a bad investment.\n"
        "2. **Optionally call market_score** or **tcv_estimate** to cross-check "
        "the market analysis against your own heuristics.\n"
        "3. Write a Partners Summary with:\n"
        "   - Scorecard: each dimension scored and justified in 1-2 sentences\n"
        "   - Weighted Total: the score from weighted_score\n"
        "   - Decision: 'Strong Buy' (≥8.5), 'Buy' (≥6.5), 'Hold' (≥5.0), "
        "or 'Pass' (<5.0)\n"
        "   - Key Rationale: the single strongest reason for the decision\n"
        "   - Key Risk: the single biggest thing that could go wrong\n"
        "   - Action Items: 2-3 concrete next steps if proceeding\n\n"

        "Format the output as a clean markdown document with a "
        "'## Partners Summary' section at the top."
    ),
    tools=[weighted_score, market_score, tcv_estimate],
)
