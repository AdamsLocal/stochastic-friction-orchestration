"""
Command-line entry point for Stochastic Friction Orchestration (SFO).

Runs a bounded-topology, two-agent workflow (Builder / Risk Assessor)
against a local Ollama model, with the Risk Assessor's review posture
driven each turn by a 2d6 oracle roll instead of by the LLM's own
(often sycophantic) judgment.

This module is exposed both as the ``sfo`` console script (see
``pyproject.toml``) and via the repo-root ``main.py`` shim, so either of
these works identically::

    sfo "Design a rate limiter for a public API"
    python main.py "Design a rate limiter" --model mistral --max-iterations 5
"""

import argparse
import os

from .graph import build_sfo_graph


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sfo",
        description="Run the Stochastic Friction Orchestration graph.",
    )
    parser.add_argument("task", help="The engineering task to hand to Agent 1 (The Builder).")
    parser.add_argument(
        "--model", default="llama3", help="Ollama model tag to use (default: llama3)."
    )
    parser.add_argument("--host", default="http://localhost:11434", help="Ollama server base URL.")
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=3,
        help="Max builder<->risk-assessor loops (default: 3).",
    )
    return parser


def render_run(final_state: dict) -> None:
    """Pretty-print the full oracle/builder/risk-assessor trace of a run."""
    print("\n" + "=" * 72)
    print("SFO RUN COMPLETE")
    print("=" * 72)
    for entry in final_state["history"]:
        if entry["role"] == "oracle":
            print(
                f"\n[iteration {entry['iteration']}] ORACLE roll={entry['total']} "
                f"dice={entry['dice']} category={entry['category']}"
            )
            print(f"  directive: {entry['directive']}")
        else:
            print(f"\n[iteration {entry['iteration']}] {entry['role'].upper()}:")
            print(entry["content"])

    print("\n" + "-" * 72)
    print(f"Approved: {final_state['approved']}  |  Iterations used: {final_state['iteration']}")
    print("-" * 72)
    print("\nFINAL BUILDER OUTPUT:\n")
    print(final_state["builder_output"])


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    # sfo.agents reads these lazily at call time, so setting them here
    # (after import) still takes effect for every LLM call in the run.
    os.environ["SFO_OLLAMA_MODEL"] = args.model
    os.environ["SFO_OLLAMA_HOST"] = args.host

    app = build_sfo_graph()

    initial_state = {
        "task": args.task,
        "builder_output": "",
        "risk_assessment": "",
        "oracle_roll": 0,
        "oracle_dice": (0, 0),
        "directive": "",
        "directive_category": "",
        "iteration": 0,
        "max_iterations": args.max_iterations,
        "approved": False,
        "history": [],
    }

    final_state = app.invoke(initial_state)
    render_run(final_state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
