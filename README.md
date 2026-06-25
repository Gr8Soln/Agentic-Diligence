# Startup Diligence — Multi-Agent Investment Analysis with AgentSpan

> A production-inspired educational repository that demonstrates multi-agent orchestration patterns through a real-world **startup due diligence and investment analysis** system.

[![Python 3.14+](https://img.shields.io/badge/python-3.14%2B-blue)](https://python.org)
[![AgentSpan](https://img.shields.io/badge/built%20with-AgentSpan-purple)](https://agentspan.dev)

---

## Overview

This repository transforms a generic Research → Writer → Editor agent pipeline into a specialised **Startup Due Diligence & Investment Analysis** system. It showcases how multiple AI agents, each with a distinct role and toolset, can be orchestrated to produce a comprehensive investment memo for any target company.

**What you'll learn:**

- How to decompose a complex analysis task into specialised agents.
- Three fundamental orchestration patterns: sequential, parallel, and nested.
- How agents use tools to interact with the real world (web search, scraping, computation).
- How AgentSpan's `>>` operator and `strategy="parallel"` compose into executable pipelines.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                    STARTUP DILIGENCE SYSTEM                          │
│                           (app/main.py)                              │
└──────┬──────────────────────────┬────────────────────────┬───────────┘
       │                          │                        │
       ▼                          ▼                        ▼
┌──────────────┐       ┌──────────────────┐      ┌───────────────────┐
│  Sequential  │       │    Parallel      │      │     Nested        │
│  (linear)    │       │  (fan-out)       │      │  (hybrid)         │
└──────┬───────┘       └────────┬─────────┘      └──────┬────────────┘
       │                        │                        │
       ▼                        ▼                        ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        AGENT LAYER                                   │
├──────────────────────────────────────────────────────────────────────┤
│  ┌────────────────┐  ┌────────────────┐  ┌─────────────────────────┐│
│  │ Company        │  │ Market         │  │ Competitor              ││
│  │ Researcher     │  │ Analyst        │  │ Analyst                 ││
│  └───────┬────────┘  └───────┬────────┘  └───────────┬─────────────┘│
│          │                   │                        │              │
│  ┌───────┴────────┐  ┌───────┴────────┐  ┌───────────┴─────────────┐│
│  │ Risk           │  │ Memo          │  │ Executive               ││
│  │ Analyst        │  │ Writer        │  │ Reviewer                ││
│  └────────────────┘  └───────────────┘  └─────────────────────────┘│
└──────────────────────────────────────────────────────────────────────┘
                         │           │
                         ▼           ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        TOOL LAYER                                    │
├──────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────────────┐ │
│  │ search_web       │  │ fetch_page       │  │ weighted_score    │ │
│  │ (Firecrawl)      │  │ (Firecrawl)      │  │ tcv_estimate     │ │
│  │                  │  │                  │  │ market_score      │ │
│  └──────────────────┘  └──────────────────┘  └────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
```

### Module structure

```
app/
├── main.py                  # Entry point with CLI
├── config/
│   └── settings.py          # Models, paths, scoring rubric
├── agents/
│   ├── company_researcher.py   # Deep company intelligence
│   ├── market_analyst.py       # Market sizing and trends
│   ├── competitor_analyst.py   # Competitive landscape mapping
│   ├── risk_analyst.py         # Multi-dimensional risk assessment
│   ├── memo_writer.py          # Investment memo synthesis
│   └── executive_reviewer.py   # Final scoring and decision
├── pipelines/
│   ├── sequential.py        # Linear chain of agents
│   ├── parallel.py          # Fan-out parallel execution
│   └── nested.py            # Hybrid sequential + parallel
├── tools/
│   ├── web_tools.py         # search_web, fetch_page
│   └── diligence_tools.py   # weighted_score, tcv_estimate, market_score
└── utils/
    ├── formatting.py        # slugify, timestamp helpers
    └── reporting.py         # render_output, save_report
reports/                      # Generated investment memos
```

---

## Orchestration Patterns

### 1. Sequential pipeline

```
Company Researcher  >>  Market Analyst  >>  Competitor Analyst  >>
Risk Analyst  >>  Memo Writer  >>  Executive Reviewer
```

Each agent receives the **full output of the previous agent** as its input. Analysis deepens linearly. This is the simplest pattern to debug, but total latency is the sum of all agent runtimes.

```python
# app/pipelines/sequential.py
sequential_pipeline = (
    company_researcher
    >> market_analyst
    >> competitor_analyst
    >> risk_analyst
    >> memo_writer
    >> executive_reviewer
)
```

**When to use:** Tasks where each step depends on the previous one — fact-finding before analysis, analysis before synthesis.

### 2. Parallel pipeline

```
         ┌── Market Analyst ──┐
Topic ───┤── Competitor Analyst─├──▶ Memo Writer ▶ Executive Reviewer
         └── Risk Analyst ────┘
```

Three analysts receive the same input and execute **concurrently**. A team agent synthesises their outputs before passing downstream.

```python
# app/pipelines/parallel.py
analyst_team = Agent(
    name="analyst_team",
    instructions="Synthesize the three analyst reports into a unified analysis...",
    agents=[market_analyst, competitor_analyst, risk_analyst],
    strategy="parallel",
)
parallel_pipeline = analyst_team >> memo_writer >> executive_reviewer
```

**When to use:** Independent analysis dimensions that can be explored simultaneously. Reduces wall-clock time but requires a strong synthesis step.

### 3. Nested pipeline

```
Company Researcher  >>  ┌── Market Analyst ──┐
                        ├── Competitor Analyst─┤  >>  Memo Writer  >>  Executive Reviewer
                        └── Risk Analyst ────┘
```

A **sequential outer chain** with a **parallel inner stage**. The company researcher builds context first; then three analysts explore different dimensions in parallel; then the memo writer and executive reviewer synthesise sequentially.

```python
# app/pipelines/nested.py
analyst_team = Agent(
    name="analyst_team",
    agents=[market_analyst, competitor_analyst, risk_analyst],
    strategy="parallel",
)
nested_pipeline = (
    company_researcher
    >> analyst_team
    >> memo_writer
    >> executive_reviewer
)
```

**When to use:** Most real-world projects. Discovery (sequential) → independent analysis (parallel) → synthesis (sequential) mirrors how human teams operate.

---

## Quick Start

### Prerequisites

- Python 3.14+
- A [Firecrawl](https://firecrawl.com) API key for web search/scraping

### Installation

```bash
# Clone and install
git clone https://github.com/gr8soln/agentic-diligence
cd agentic-diligence

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate    # Linux/macOS
.venv\Scripts\activate       # Windows

# Install
pip install -e .
```

### Configure

```bash
# Create a .env file
echo "FIRECRAWL_API_KEY=fc-..." > .env
```

### Run

```bash
# Interactive mode (prompts for pipeline mode and company)
python -m app.main

# Run sequentially on a specific startup
python -m app.main sequential --topic "Rivian Automotive"

# Run parallel analysis
python -m app.main parallel --topic "Anthropic"

# Run nested pipeline
python -m app.main nested --topic "Stripe"

# Run as a long-running worker (server mode)
python -m app.main worker
```

---

## Sample Output

After running `python -m app.main nested --topic "Rivian Automotive"`, the generated report (`reports/nested-rivian-automotive-20260624T120000Z.md`) contains:

```markdown
# Investment Memo: Rivian Automotive

_Mode: nested_
_Investment score: **7.3/10**_

## Partners Summary

| Dimension  | Score | Justification                                    |
|------------|-------|--------------------------------------------------|
| Team       | 8.0   | Proven leadership from Amazon/Rivian alumni      |
| Market     | 8.5   | EV market growing at 25% CAGR, $800B+ TAM        |
| Product    | 7.0   | R1T/R1S differentiated, R2 mass-market pending   |
| Competition| 5.5   | Tesla, Ford, GM, Lucid — crowded field           |
| Risks      | 6.0   | Capital-intensive, supply-chain concentration    |
| Financials | 6.5   | Improving gross margins, $10B+ cash runway       |

**Weighted Total: 7.3 — Buy**

**Key Rationale:** Rivian is positioned as the leading pure-play adventure EV
manufacturer with strong product-market fit in a rapidly growing market. The R2
launch represents a major TAM expansion opportunity.

**Key Risk:** Capital requirements for scaling production may require additional
dilutive financing before reaching unit profitability.

**Action Items:**
1. Schedule factory tour and management meeting
2. Review R2 pre-order conversion data
3. Assess IRA tax-credit exposure
```

---

## The `>>` Operator: How AgentSpan Chains Agents

AgentSpan uses Python's `>>` operator to compose agents into pipelines:

```python
pipeline = researcher >> writer >> editor
```

Under the hood, `>>` returns a `Pipeline` object that, when executed, passes each agent's output as the next agent's input. The execution is lazy — nothing runs until you call `agentspan.agents.run()` inside a `Runtime` context.

For parallel execution, AgentSpan uses the `agents=` parameter with `strategy="parallel"`. The orchestrator agent receives the topic, fans it out to all sub-agents concurrently, then runs its own instruction on the collected outputs.

---

## Tooling

Agents access the outside world through **tools** — Python functions decorated with `@tool`:

| Tool | Agent(s) | Description |
|---|---|---|
| `search_web` | Researcher, Market, Competitor, Risk | Web search via Firecrawl |
| `fetch_page` | Researcher, Market, Competitor, Risk | Page scraping to markdown |
| `weighted_score` | Executive Reviewer | Weighted score computation |
| `tcv_estimate` | Executive Reviewer | Simple DCF-like valuation |
| `market_score` | Executive Reviewer | Market opportunity heuristic |

Tools declared with `credentials=["FIRECRAWL_API_KEY"]` are automatically resolved from environment variables by AgentSpan at runtime.

---

## License

MIT

---

## Educational Use

This repository is designed for engineers learning multi-agent orchestration. Each module is deliberately small and self-contained, with docstrings explaining both the "what" and the "why." The three pipeline files in `app/pipelines/` are the best starting point.
