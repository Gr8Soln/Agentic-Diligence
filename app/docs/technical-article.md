# Orchestrating Startup Due Diligence with Multi-Agent AI Systems

> **Author:** Senior Engineer, AI Infrastructure  
> **Level:** Intermediate  
> **Reading time:** 15 minutes

---

## 1. Why Multi-Agent Systems Matter

Most production LLM applications follow the same pattern: a single prompt, a single model call, a single output. For many use cases — summarisation, translation, simple Q&A — that's enough. But the moment you ask an LLM to perform a task that requires **multiple distinct reasoning steps**, **external data**, or **competing analytical perspectives**, the monolithic approach breaks down.

A single agent asked to "analyse this startup and produce an investment memo" has to hold everything in one context window: company research, market sizing, competitor analysis, risk assessment, memo formatting, and a go/no-go decision. That's too many hats. The result is either a shallow analysis or a hallucinated one.

Multi-agent systems solve this through **decomposition**. Instead of one agent doing everything, you create several specialised agents, each with:

- A narrow, well-defined role.
- Access to specific tools.
- A clear interface to its neighbours.

This repository demonstrates decomposition through a practical lens: **startup due diligence and investment analysis**. It's built on [AgentSpan](https://agentspan.dev), a lightweight Python framework for composing agents into executable pipelines.

---

## 2. Agent Specialisation

Let's look at how we define an agent. Here's our Company Researcher:

```python
from agentspan.agents import Agent
from app.config.settings import DEFAULT_MODEL
from app.tools.web_tools import fetch_page, search_web

company_researcher = Agent(
    name="company_researcher",
    model=DEFAULT_MODEL,
    instructions=(
        "You are a venture-research analyst performing deep diligence.\n\n"
        "1. Call **search_web** with the company name plus keywords like "
        "'funding', 'product', 'founding team'.\n"
        "2. Fetch the 3-4 most informative pages with **fetch_page**.\n"
        "3. Synthesize into: Company Overview, Founding Team, "
        "Product/Technology, Traction, Funding History.\n"
        "4. Always end with '## Sources' listing every URL fetched."
    ),
    tools=[search_web, fetch_page],
)
```

This agent has three things that define it:

**Role.** The `instructions` field is the agent's system prompt. It's long and specific — not because the model needs hand-holding, but because **specificity is the only defence against skimming**. A vague prompt ("research the company") produces bullet-point lists. A structured prompt with named sections produces structured output.

**Tools.** The `tools` parameter binds two functions — `search_web` and `fetch_page` — that the agent can call during execution. Tools are the agent's interface to the real world. Without them, the agent would rely entirely on its training data, which for a fast-moving startup is guaranteed to be stale.

**Identity.** The `name` is more than a label. AgentSpan uses it for logging, error messages, and — in parallel execution — attributing outputs back to the right agent.

### The tool contract

Each tool is a plain Python function decorated with `@tool`:

```python
@tool(credentials=["FIRECRAWL_API_KEY"])
def search_web(query: str, limit: int = 5) -> list[dict]:
    """Search the web via Firecrawl. Returns {title, url, description}."""
    from firecrawl import Firecrawl
    fc = Firecrawl(api_key=os.environ["FIRECRAWL_API_KEY"])
    response = fc.search(query, limit=limit)
    return [
        {"title": r.title or "", "url": r.url or "", "description": r.description or ""}
        for r in (response.web or [])
    ]
```

The `credentials` declaration tells AgentSpan to resolve `FIRECRAWL_API_KEY` from the environment. The function signature serves as the LLM's API documentation — models read type hints and docstrings to understand what a tool does and how to call it. This means your docstrings need to be precise: they're not just for human readers, they're part of the run-time contract between the framework and the model.

---

## 3. Sequential Workflows

Our sequential pipeline is the simplest pattern:

```python
sequential_pipeline = (
    company_researcher
    >> market_analyst
    >> competitor_analyst
    >> risk_analyst
    >> memo_writer
    >> executive_reviewer
)
```

Each `>>` operator composes two agents into a chain. AgentSpan's `>>` returns a `Pipeline` object — it doesn't execute anything until you call `run()`. The execution flow is:

1. `company_researcher` receives the topic.
2. Its output is passed as the input to `market_analyst`.
3. And so on through the chain.

**Why six agents?** Because each has one job. The Company Researcher gathers facts. The Market Analyst sizes the opportunity. The Competitor Analyst maps the landscape. The Risk Analyst finds vulnerabilities. The Memo Writer synthesises. The Executive Reviewer scores and decides.

A single agent instructed to "do all of the above" would produce worse analysis because:
- **Context dilution**: early findings push later instructions out of the context window.
- **Tool confusion**: it would have access to every tool at once, increasing the chance of calling the wrong one.
- **Voice inconsistency**: research notes, analytical reasoning, and an investment memo have different tones. A single agent oscillates between them.

### The user's guide to the >> operator

Under the hood, `>>` constructs a directed graph. AgentSpan's runtime walks this graph depth-first, feeding each node's output into the next. If an agent throws an exception (rate limit, tool failure, refusal), the runtime surfaces the error in the execution result — it doesn't silently swallow it.

```python
with AgentRuntime() as runtime:
    result = run(pipeline, topic, runtime=runtime)
    print(result.status)    # "completed" or "failed"
    print(result.output)    # the final executive reviewer's output
```

---

## 4. Parallel Workflows

Analysis doesn't have to be linear. The three analyst roles — Market, Competitor, Risk — are **independent**: none needs to read the others' output before producing its own. That makes them candidates for parallel execution.

```python
analyst_team = Agent(
    name="analyst_team",
    instructions=(
        "Synthesize the three analyst reports into one cohesive analysis. "
        "Resolve any contradictions and consolidate sources."
    ),
    agents=[market_analyst, competitor_analyst, risk_analyst],
    strategy="parallel",
)

parallel_pipeline = analyst_team >> memo_writer >> executive_reviewer
```

When AgentSpan encounters a parent agent with `agents=[...]` and `strategy="parallel"`, it:

1. Receives the input topic or previous stage's output.
2. **Dispatches the same input to all sub-agents simultaneously**.
3. Collects their outputs.
4. Invokes the parent agent's own instructions on the collected outputs to produce a synthesis.

The wall-clock time of the parallel stage is roughly the **maximum** of the three agents' runtimes, not the sum. If Market takes 20 seconds, Competitor takes 15, and Risk takes 25, the parallel stage completes in ~25 seconds — versus 60 seconds sequentially.

### The synthesis problem

Parallel execution has a hidden cost: **synthesis**. Each analyst produces output in its own voice, with its own level of detail and its own sources. The parent agent has to merge these into a coherent document. This is a non-trivial reasoning task, and if the synthesis prompt is weak, you get:

- Repetition ("as noted by both the market analyst and risk analyst..." × 3).
- Contradictions (Market says "growing rapidly," Risk says "growth is slowing").
- Source fragmentation (three separate "## Sources" sections).

Our synthesis prompt addresses this explicitly:

> "Identify cross-cutting themes and resolve any contradictions you spot. End with '## Sources' that consolidates all cited URLs."

This works because it gives the model a concrete structure (themes, contradictions, consolidated sources) rather than a vague "write a summary."

---

## 5. Nested Workflows

The most powerful pattern combines sequential and parallel into a **nested** structure:

```python
nested_pipeline = (
    company_researcher
    >> analyst_team   # parallel: market, competitor, risk
    >> memo_writer
    >> executive_reviewer
)
```

This mirrors how human teams actually work:

1. **Discover** (sequential): One person researches the company.
2. **Analyse** (parallel): Multiple people examine different dimensions.
3. **Synthesise** (sequential): One person writes the report, another approves it.

The nested pattern solves a fundamental problem with purely parallel execution: **shared context**. In the pure parallel pipeline, all three analysts receive the same raw topic. But in the nested pipeline, they receive the company researcher's detailed brief. That means the Market Analyst can say "as noted in the company overview, their primary revenue stream is...", creating a coherent narrative thread across the entire analysis.

### Composition, not inheritance

AgentSpan lets you compose these patterns freely because `>>` works on any `Agent` — whether it's a leaf agent or an orchestrator with sub-agents. A parallel team inside a sequential chain is just one composition. You could equally have:

- A sequential sub-pipeline inside a parallel fan-out.
- A parallel team that itself contains parallel sub-teams.
- Three parallel teams, each with a different strategy, feeding into a sequential chain.

This is composition over inheritance applied to agent orchestration. Each piece is simple. The complexity lives in the wiring, not in the pieces themselves.

---

## 6. Tool Usage Patterns

Tools are where agents touch the real world. Throughout our diligence system, tools serve three distinct purposes:

### Research tools (search_web, fetch_page)

Used by the four research-type agents. The pattern is always:

1. `search_web(query)` → returns titles and URLs.
2. `fetch_page(url)` → returns full content as markdown.

This two-step dance is deliberate. Search results alone are too thin for analysis; full pages alone would require too many API calls to filter. The agent searches first, evaluates the snippets, then fetches only the most promising results.

### Computational tools (weighted_score, tcv_estimate)

Used only by the Executive Reviewer. These are **deterministic functions** that provide numerical rigour the LLM can't do reliably on its own:

```python
@tool
def weighted_score(scores: dict[str, float]) -> dict:
    weighted = {}
    total = 0.0
    for dimension, weight in SCORE_WEIGHTS.items():
        raw = scores.get(dimension, 0.0)
        clamped = max(0.0, min(raw, MAX_SCORE))
        weighted[dimension] = round(clamped * weight, 2)
        total += weighted[dimension]
    return {"weighted_total": round(total, 2), "breakdown": weighted}
```

LLMs are notoriously bad at arithmetic, especially inside long generations. By offloading the weighted-score calculation to a tool, we guarantee correctness regardless of how much text the model has produced before calling it.

### Tool availability by agent

Each agent only sees the tools it needs. The Company Researcher has `search_web` and `fetch_page` but not `weighted_score`. The Executive Reviewer has `weighted_score` and `tcv_estimate` but not `search_web`. This **principle of least privilege** reduces hallucination risk — if an agent can't call a tool, it can't misuse it.

---

## 7. Runtime Execution

Let's trace what happens when you run `python -m app.main nested --topic "Rivian Automotive"`:

```
┌──────────────────────────────────────────────────────────────┐
│ 1. main() parses args → mode="nested", topic="Rivian..."    │
│ 2. Looks up nested_pipeline from PIPELINES dict              │
│ 3. Opens AgentRuntime context                                │
│ 4. Calls run(nested_pipeline, topic, runtime=runtime)        │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────┐
│ 5. Runtime traverses pipeline graph:                         │
│                                                              │
│    company_researcher (sequential step 1)                    │
│      → calls search_web("Rivian Automotive funding...")      │
│      → fetches 3-4 pages                                     │
│      → outputs research brief                                │
│                              │                                │
│                              ▼                                │
│    analyst_team (parallel step 2)                             │
│      ├── market_analyst (receives research brief)            │
│      ├── competitor_analyst (receives research brief)        │
│      └── risk_analyst (receives research brief)              │
│      → all three run concurrently                            │
│      → team agent synthesises outputs                        │
│                              │                                │
│                              ▼                                │
│    memo_writer (sequential step 3)                            │
│      → produces formal investment memo                       │
│                              │                                │
│                              ▼                                │
│    executive_reviewer (sequential step 4)                     │
│      → calls weighted_score() for numerical scoring          │
│      → outputs Partners Summary with decision                │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────┐
│ 6. save_report() writes result to reports/                   │
└──────────────────────────────────────────────────────────────┘
```

### Worker mode

AgentSpan also supports **server mode**:

```python
def serve_worker():
    with AgentRuntime() as runtime:
        runtime.serve(nested_pipeline, blocking=True)
```

This starts a long-running process that accepts execution requests, typically via an HTTP API or message queue. The pipeline is loaded once and reused across requests. Worker mode is how you'd integrate this system into a production application — a web dashboard, a Slack bot, or a scheduled batch processor.

---

## 8. Architectural Tradeoffs

### Sequential vs Parallel vs Nested

| Dimension | Sequential | Parallel | Nested |
|---|---|---|---|
| **Latency** | Sum of all agents | Max of parallel agents | Discovery + max of parallel + synthesis |
| **Context quality** | Each agent sees full prior output | Sub-agents see only initial input | Sub-agents see discovery context |
| **Synthesis complexity** | None (built into chain) | High (team agent must merge) | Medium (team merges + outer chain refines) |
| **Debugging** | Trivial (linear trace) | Harder (concurrent traces) | Hardest (mixed traces) |
| **Best for** | Deep-dive analysis | Independent exploration | Real-world projects |

### General lessons

**Don't over-specialise.** Six agents is right for this domain. Sixteen would be overkill. Each agent should own a genuine cognitive chunk — not a single sentence of instruction.

**Tool scope matters.** Give agents too many tools and they waste time choosing between them. Give them the wrong tools and they hallucinate. Match tool sets to agent roles.

**Prompts are configuration.** The instructions field is not "a prompt" in the prompt-engineering sense — it's the agent's job description. It should be specific enough that a human contractor could follow it without asking for clarification.

**Pin model tiers to agent complexity.** Simple research agents can use a faster, cheaper model. The Executive Reviewer, which does heavier reasoning and synthesis, should use a tier above. AgentSpan's per-agent `model=` parameter makes this straightforward.

**Reports are the ground truth.** Every pipeline run saves a markdown file. This gives you an audit trail and makes it trivially easy to compare outputs across modes, model versions, or prompt changes. Never throw away an execution result — you'll want it for debugging later.

---

## 9. Running the Code

```bash
# Install
pip install -e .

# Run nested diligence (recommended mode)
python -m app.main nested --topic "Stripe"

# Run sequential diligence
python -m app.main sequential --topic "Anthropic"

# Run parallel analysis
python -m app.main parallel --topic "Rivian Automotive"

# Start worker mode
python -m app.main worker
```

Reports land in `reports/` as markdown files with timestamps.

---

## Further Reading

- [AgentSpan Documentation](https://agentspan.dev)
- [Anthropic's Building Effective Agents](https://docs.anthropic.com/en/docs/build-with-claude/agentic)
- [OpenAI's Agent Patterns](https://platform.openai.com/docs/guides/agents)

---

*This article accompanies the **[startup-diligence](https://github.com/gr8soln/startup-diligence)** repository. The complete source code, including all three pipeline patterns and the full agent definitions, is available under an MIT license.*
