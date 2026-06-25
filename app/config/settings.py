from pathlib import Path


DEFAULT_MODEL = "openai/gpt-4o-mini"
REVIEWER_MODEL = "openai/gpt-4o-mini" 

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)

MODES = {"sequential", "parallel", "nested", "worker"}

MAX_PAGE_CHARS = 4000

SCORE_WEIGHTS = {
    "team": 0.20,
    "market": 0.25,
    "product": 0.20,
    "competition": 0.15,
    "risks": 0.10,
    "financials": 0.10,
}

MAX_SCORE = 10.0
PASS_THRESHOLD = 6.5
