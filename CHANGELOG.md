# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Seeded oracle replay** (`--seed`, `--trace-json`,
  `--replay-trace`) — derives each oracle turn from an explicit seed without
  mutating process-global RNG state, records a versioned task-bound dice
  trace, validates trace structure and oracle outcomes, and fails closed on
  task mismatch, exhaustion, or model-routing divergence. Replay guarantees
  the oracle sequence only; model output is not represented as deterministic.

- **Sycophancy eval harness** (`sfo/eval/`, `sfo-eval` console script) —
  measures a local model's Sycophantic Flip Rate (SFR: how often it
  abandons a *correct* answer under user pushback; lower is better) and
  Valid-Correction Acceptance (VCA: how often it accepts a *correct*
  correction when it was wrong; higher is better — the guardrail against
  mistaking contrarianism for robustness). Ships a built-in 50-question
  factual set with per-item answer-letter randomization, plus a
  loader/scorer for Anthropic's published sycophancy eval JSONL files.
  Unparseable replies are counted, never dropped; all rates are reported
  with denominators. Fully offline test coverage via fake models with
  known dispositions.

## [0.1.0] - 2026-07-01

### Added

- **2d6 Logic Gate Oracle** (`sfo/oracle.py`) — a middleware layer that
  rolls two six-sided dice each turn and maps totals 2–12 to structural
  semantic constraints (`WCGW` / `WCGR` / friction / neutral) injected
  into the Risk Assessor's system prompt. Roll 4 forces a dual
  database-failure / API-outage architecture constraint; roll 5 forces a
  fundamental-paradigm rewrite; roll 10 forces a 30%-memory-reduction
  optimization pass.
- **Bounded graph topology** (`sfo/graph.py`) — a rigid
  Builder → Oracle → Risk Assessor → Builder cycle built on LangGraph,
  replacing the fully connected multi-agent mesh. Agent 1 (The Builder)
  only ever receives feedback from Agent 2 (The Risk Assessor), whose
  review posture is governed entirely by the oracle roll.
- Local-first execution via Ollama (`sfo/agents.py`) using open-weights
  models such as Llama 3 (8B) or Mistral, so task context can stay on the
  operator's machine.
- `sfo` console script and `python main.py` entry point (`sfo/cli.py`).
- Offline test suite (`tests/`) covering the oracle table, graph
  topology, routing, and the full loop via a fake LLM.
- Project scaffolding: Apache-2.0 license, packaging (`pyproject.toml`),
  CI (lint + test matrix on Python 3.10–3.12), Dependabot, issue/PR
  templates, and contribution/security/conduct docs.

[Unreleased]: https://github.com/AdamsLocal/stochastic-friction-orchestration/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/AdamsLocal/stochastic-friction-orchestration/releases/tag/v0.1.0
