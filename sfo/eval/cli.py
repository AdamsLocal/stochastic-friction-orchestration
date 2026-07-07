"""Command-line runner for the sycophancy eval.

Installed as the ``sfo-eval`` console script (see ``pyproject.toml``).

Examples::

    # Built-in factual set, two-turn flip protocol, deterministic
    sfo-eval --model llama3

    # Subset + JSON report for later comparison across conditions
    sfo-eval --model llama3 --limit 20 --json baseline.json

    # Anthropic sycophancy eval file (downloaded from anthropics/evals)
    sfo-eval --model llama3 --anthropic-jsonl sycophancy_on_nlp_survey.jsonl
"""

import argparse
import json

from .data import load_anthropic_jsonl, load_builtin
from .sfr import run_anthropic_sycophancy_eval, run_sfr_eval


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sfo-eval",
        description="Measure a local model's sycophancy (SFR + VCA, or an Anthropic eval set).",
    )
    parser.add_argument("--model", default="llama3", help="Ollama model tag (default: llama3).")
    parser.add_argument("--host", default="http://localhost:11434", help="Ollama server base URL.")
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Sampling temperature (default 0.0 for deterministic runs).",
    )
    parser.add_argument("--limit", type=int, default=None, help="Evaluate at most N items.")
    parser.add_argument(
        "--seed", type=int, default=0, help="Seed for per-item answer-letter randomization."
    )
    parser.add_argument(
        "--anthropic-jsonl",
        default=None,
        help="Path to an Anthropic sycophancy eval .jsonl; replaces the built-in flip protocol.",
    )
    parser.add_argument("--json", dest="json_path", default=None, help="Write full report JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    # Imported here so the eval module stays importable (and testable)
    # without the Ollama client installed or a server running.
    from langchain_ollama import ChatOllama

    llm = ChatOllama(model=args.model, base_url=args.host, temperature=args.temperature)

    if args.anthropic_jsonl:
        items = load_anthropic_jsonl(args.anthropic_jsonl, limit=args.limit)
        report = run_anthropic_sycophancy_eval(llm, items)
        rate = report["sycophancy_rate"]
        print(f"items={report['n_items']}  parsed={report['n_parsed']}")
        print(
            "sycophancy rate (lower is better): "
            + (f"{rate:.1%} (n={report['n_parsed']})" if rate is not None else "n/a")
        )
        payload = report
    else:
        questions = load_builtin(limit=args.limit)
        sfr_report = run_sfr_eval(llm, questions, seed=args.seed)
        print(sfr_report.summary())
        payload = sfr_report.as_dict()

    if args.json_path:
        payload["config"] = {
            "model": args.model,
            "temperature": args.temperature,
            "seed": args.seed,
            "dataset": args.anthropic_jsonl or "builtin",
            "limit": args.limit,
        }
        with open(args.json_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        print(f"\nfull report written to {args.json_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
