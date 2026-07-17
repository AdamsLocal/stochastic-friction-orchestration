"""Command-line entry point for SFO."""

import argparse
import os
import sys

from .graph import build_sfo_graph
from .replay import ReplayTraceError, build_trace, load_replay_trace, save_trace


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
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--seed",
        type=int,
        help="Deterministically derive each oracle roll from this integer seed.",
    )
    source.add_argument(
        "--replay-trace",
        metavar="PATH",
        help="Replay the exact oracle dice in an sfo.oracle-trace/1 file.",
    )
    parser.add_argument(
        "--trace-json",
        metavar="PATH",
        help="Atomically write the oracle sequence and outcome as JSON.",
    )
    return parser


def render_run(final_state: dict) -> None:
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
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    if args.max_iterations < 1:
        parser.error("--max-iterations must be at least 1")

    replay_dice: list[tuple[int, int]] = []
    replay_expected_iterations: int | None = None
    if args.replay_trace:
        try:
            replay_dice, replay_expected_iterations = load_replay_trace(
                args.replay_trace, args.task
            )
        except ReplayTraceError as error:
            parser.error(str(error))
        if args.max_iterations < replay_expected_iterations:
            parser.error("--max-iterations is smaller than the replay trace")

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
        "oracle_seed": args.seed,
        "oracle_replay": bool(args.replay_trace),
        "oracle_replay_dice": replay_dice,
        "iteration": 0,
        "max_iterations": args.max_iterations,
        "approved": False,
        "history": [],
    }
    try:
        final_state = app.invoke(initial_state)
    except ReplayTraceError as error:
        print(f"Replay failed closed: {error}", file=sys.stderr)
        return 2
    render_run(final_state)

    if (
        replay_expected_iterations is not None
        and final_state["iteration"] != replay_expected_iterations
    ):
        print(
            "Replay diverged: model routing consumed "
            f"{final_state['iteration']} of {replay_expected_iterations} oracle turns.",
            file=sys.stderr,
        )
        return 2
    if args.trace_json:
        save_trace(args.trace_json, build_trace(args.task, args.seed, final_state))
        print(f"\nOracle trace: {args.trace_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
