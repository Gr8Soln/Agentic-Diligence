#!/usr/bin/env python
"""
Startup Due Diligence & Investment Analysis System

A multi-agent orchestration system built with AgentSpan that performs
deep-dive diligence on a target startup and produces an investment memo.

Usage
-----
::

    python -m app.main                 # interactive mode
    python -m app.main sequential      # run in a specific mode
    python -m app.main nested --topic "Rivian Automotive"
    python -m app.main worker          # start as a long-running worker
"""

import argparse
import logging
import sys

from agentspan.agents import AgentRuntime, run

from app.config.settings import MODES
from app.pipelines.nested import nested_pipeline
from app.pipelines.parallel import parallel_pipeline
from app.pipelines.sequential import sequential_pipeline
from app.utils.reporting import render_output, save_report

# Suppress noisy INFO logs from underlying SDKs.
logging.basicConfig(level=logging.WARNING, force=True)


# ── Pipeline registry ──────────────────────────────────────────────────────────
# Maps mode name → (pipeline, description) to keep argument parsing simple.
PIPELINES: dict[str, tuple] = {
    "sequential": (sequential_pipeline, "Linear chain of 6 agents"),
    "parallel": (parallel_pipeline, "Parallel analyst team + memo + review"),
    "nested": (nested_pipeline, "Company research → parallel team → memo → review"),
}


# ── CLI ────────────────────────────────────────────────────────────────────────
def build_parser() -> argparse.ArgumentParser:
    """Set up the argument parser."""
    parser = argparse.ArgumentParser(
        description="Startup Due Diligence & Investment Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python -m app.main                          # interactive\n"
            "  python -m app.main sequential                # sequential diligence\n"
            "  python -m app.main parallel --topic Stripe   # parallel analysis\n"
            "  python -m app.main nested                    # nested pipeline\n"
            "  python -m app.main worker                    # serve via runtime\n"
        ),
    )
    parser.add_argument(
        "mode",
        nargs="?",
        choices=sorted(MODES),
        help="Pipeline mode (default: interactive prompt)",
    )
    parser.add_argument(
        "--topic",
        "-t",
        default=None,
        help="Company or startup name to analyse",
    )
    return parser


def interactive_mode() -> str:
    """Prompt the user for a pipeline mode."""
    while True:
        choice = (
            input(f"Pipeline mode {sorted(MODES)}: ").strip().lower()
        )
        if choice in MODES:
            return choice
        if not choice:
            return "nested"
        print(f"Invalid. Pick from {sorted(MODES)}.")


def run_pipeline(mode: str, topic: str) -> None:
    """
    Execute the chosen pipeline against *topic* and save the result.

    Steps
    -----
    1. Look up the pipeline from ``PIPELINES``.
    2. Open an ``AgentRuntime`` context (manages API client lifecycle).
    3. Call ``run(pipeline, topic, runtime=runtime)``.
    4. Render and save the report to ``reports/``.
    """
    if mode == "worker":
        serve_worker()
        return

    pipeline, desc = PIPELINES[mode]
    print(f"\nRunning *{mode}* pipeline: {desc}")
    print(f"Target: {topic}\n")

    with AgentRuntime() as runtime:
        result = run(pipeline, topic, runtime=runtime)

        print(f"Execution ID:  {result.execution_id}")
        print(f"Status:        {result.status}")
        print(f"Tokens used:   {result.usage}")

        path = save_report(mode, topic, result.output)
        print(f"\nReport saved → {path}")


def serve_worker() -> None:
    """Start the AgentSpan runtime in worker (server) mode.

    The runtime listens for incoming execution requests indefinitely.
    This is useful when the pipeline is consumed by an external
    application (e.g. a web backend or Slack bot).
    """
    print("Starting AgentSpan worker (Ctrl+C to stop)...")
    with AgentRuntime() as runtime:
        runtime.serve(nested_pipeline, blocking=True)


# ── Entry point ────────────────────────────────────────────────────────────────
def main() -> None:
    args = build_parser().parse_args()
    mode = args.mode or interactive_mode()

    if mode == "worker":
        serve_worker()
        return

    topic = (
        args.topic
        or input("Company / startup to analyse: ").strip()
        or "Rivian Automotive"
    )
    run_pipeline(mode, topic)


if __name__ == "__main__":
    main()
