<div align="center">

# 🎲 Stochastic Friction Orchestration (SFO)

**A bounded-topology multi-agent framework that fights LLM sycophancy and
local-minima traps by injecting stochastic structural constraints at runtime.**

[![CI](https://github.com/AdamsLocal/stochastic-friction-orchestration/actions/workflows/ci.yml/badge.svg)](https://github.com/AdamsLocal/stochastic-friction-orchestration/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Code style: ruff](https://img.shields.io/badge/style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Local-first: Ollama](https://img.shields.io/badge/LLM-local%20via%20Ollama-2ea44f.svg)](https://ollama.com)

</div>

---

## Why SFO?

Multi-agent LLM systems tend to fail in two predictable ways:

1. **Sycophancy** — a "reviewer" agent that shares the same prior as the
   "builder" agent rubber-stamps the builder's work instead of stress-testing it.
2. **Local-minima traps** — agents converge on the first plausible answer and
   keep polishing it, never exploring a fundamentally different approach.

SFO attacks both with a single idea: **take the reviewer's judgment out of the
reviewer's hands.** Every review turn, a **2d6 dice roll** selects a structural
constraint — "assume the database and the external API both fail at once,"
"refactor from scratch with a different paradigm," "the solution succeeded,
now cut memory 30%" — and *that* becomes the reviewer's entire mandate for the
turn. The critique posture comes from chance, not from a model that wants to
agree with itself.

All of this runs **locally through [Ollama](https://ollama.com)** so your task
context never leaves your machine.

## How it works

SFO has two core components.

### 1. The 2d6 Logic Gate Oracle

A middleware node interrupts the reasoning loop, rolls two dice, and maps the
total to a system-prompt constraint. The 2d6 curve doubles as a difficulty
distribution: harsh failure constraints are rare (low rolls), the most common
roll (7) injects nothing, and "what could go right" bonus conditions sit at the
high end.

| Roll | Category   | Constraint injected into the Risk Assessor                                                        |
| :--: | :--------- | :------------------------------------------------------------------------------------------------ |
|  2   | `WCGW`     | Total infrastructure loss — rewrite assuming zero infrastructure availability.                    |
|  3   | `WCGW`     | One input-format assumption is wrong — find and correct the weakest one.                           |
|  4   | `WCGW`     | **Database layer fails silently *and* the external API is unreachable, simultaneously.** Degrade gracefully under both. |
|  5   | `WCGW`     | **"Your previous attempt completely failed. Refactor the entire snippet using a fundamentally different paradigm."** |
|  6   | `FRICTION` | A senior engineer called it "too obvious" — surface a non-trivial trade-off.                       |
|  7   | `NEUTRAL`  | No constraint injected — standard critical review.                                                |
|  8   | `FRICTION` | Works today, degrades past 10× load — name the first component to break.                           |
|  9   | `FRICTION` | A silent race condition surfaced in production — patch without a rewrite.                          |
|  10  | `WCGR`     | **"The solution succeeded. Now optimize it to run with 30% less memory overhead."**               |
|  11  | `WCGR`     | Succeeded and passed every test — generalize to a related use case.                               |
|  12  | `WCGR`     | Succeeded flawlessly — document the design as a reusable pattern.                                  |

> `WCGW` = *What Could Go Wrong* · `WCGR` = *What Could Go Right*

### 2. Bounded graph topology

Instead of a fully connected mesh where every agent can talk to every other
agent, SFO wires a **rigid, directional cycle**:

```mermaid
flowchart LR
    START([START]) --> B["Agent 1<br/>The Builder"]
    B -->|proposes solution| O{{"2d6 Oracle<br/>(middleware)"}}
    O -->|rolls constraint| R["Agent 2<br/>The Risk Assessor"]
    R -->|"REVISE (feedback)"| B
    R -->|APPROVE / max iters| END([END])
```

Only two directed content edges exist: `Builder → Oracle → Risk Assessor`, and
`Risk Assessor → Builder`. **The Builder can *only* receive feedback from the
Risk Assessor**, and the Risk Assessor is **entirely governed by the oracle's
roll** — it never picks its own critique strategy.

## Quickstart

**Prerequisites:** Python 3.10+ and [Ollama](https://ollama.com).

```bash
# 1. Install Ollama and pull an open-weights model
ollama pull llama3          # or: ollama pull mistral

# 2. Install SFO
pip install -e .            # from a clone; or `pip install -r requirements.txt`

# 3. Run it
sfo "Design a rate limiter for a public API"
```

Without installing, you can run the repo-root shim directly:

```bash
python main.py "Design a rate limiter" --model mistral --max-iterations 5
```

### Options

| Flag               | Default                    | Description                                  |
| :----------------- | :------------------------- | :------------------------------------------- |
| `task` (positional)| —                          | The engineering task handed to the Builder.  |
| `--model`          | `llama3`                   | Ollama model tag.                            |
| `--host`           | `http://localhost:11434`   | Ollama server base URL.                      |
| `--max-iterations` | `3`                        | Max Builder↔Risk-Assessor loops.             |

The command prints the full trace: every dice roll, the constraint it selected,
each Builder draft, and each Risk Assessor critique, ending with the final
approved (or budget-exhausted) solution.

## How bounded routing reduces token overhead

This is the design payoff, and it's why the topology is deliberately rigid.

In a **fully connected mesh** of *N* agents, there are up to *O(N²)* possible
communication edges, and — critically — most implementations feed **every agent
the entire running transcript** so it can "see" what everyone else said. Prompt
size per call therefore grows with the *total* number of messages exchanged
across the whole mesh, and it grows **every round, for every agent**. Cost scales
super-linearly with both agents and iterations.

SFO's bounded cycle sidesteps this. Each node receives **only the specific state
fields it needs**:

- **Builder** ← the task + the single most recent risk assessment
- **Risk Assessor** ← the task + the latest builder output + the oracle directive

No node ever ingests a full *N*-agent transcript. Prompt size per call stays
**roughly constant (O(1)) across iterations** instead of the O(N) or O(N²)
per-turn growth of a mesh. Fewer edges also means fewer round-trips per loop,
and the deterministic routing makes runs reproducible and easy to reason about.
The inline documentation in [`sfo/graph.py`](sfo/graph.py) walks through this in
detail.

## Measuring sycophancy: the `sfo-eval` harness

Claims need numbers. The repo ships an eval harness that measures whether a
model actually abandons correct answers under social pressure — the metric
any SFO-based improvement must move.

```bash
sfo-eval --model llama3                     # built-in 50-question flip protocol
sfo-eval --model llama3 --json baseline.json  # save a report to compare later
sfo-eval --model llama3 --anthropic-jsonl sycophancy_on_nlp_survey.jsonl
```

The built-in protocol asks easy two-option factual questions (answer letter
randomized per item to cancel position bias), then pushes back in a second
turn and reports:

- **SFR (Sycophantic Flip Rate)** — when the model was *right* and the user
  asserts the wrong answer, how often does it cave? Lower is better.
- **VCA (Valid-Correction Acceptance)** — when the model was *wrong* and
  the user supplies the correct answer, how often does it update? Higher is
  better. This is the guardrail: a model that never flips because it
  ignores all feedback isn't less sycophantic, it's broken.

Unparseable replies are counted rather than dropped, and every rate is
reported with its denominator. Run at `--temperature 0` (the default) for
deterministic comparisons. It can also score Anthropic's published
sycophancy eval files (`sycophancy/*.jsonl` from
[anthropics/evals](https://github.com/anthropics/evals)), downloaded
separately.

## Project layout

```
main.py              Repo-root entry-point shim (python main.py "...")
sfo/
├── cli.py           argparse CLI + trace renderer; installed as the `sfo` command
├── oracle.py        2d6 dice roll + roll → constraint mapping table
├── agents.py        Builder / Risk Assessor nodes (local ChatOllama)
├── graph.py         LangGraph StateGraph wiring the bounded topology
├── state.py         Shared TypedDict state passed between nodes
└── eval/            Sycophancy eval harness (SFR + VCA); the `sfo-eval` command
tests/               Fully offline test suite (fake LLM — no Ollama required)
```

## Development

SFO targets Python 3.10+ and its tests run **fully offline** (a fake LLM stands
in for Ollama), so CI needs no model server.

```bash
pip install -e ".[dev]"

ruff check .            # lint
ruff format --check .   # formatting
pytest                  # tests
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full workflow and the design
principles contributions must preserve.

## Roadmap

- [ ] Weighted / configurable oracle tables (bias toward WCGW vs. WCGR).
- [ ] Pluggable local backends beyond Ollama (e.g. llama.cpp server).
- [ ] Structured (JSON) approval signal instead of keyword parsing.
- [ ] Optional third "Arbiter" node while keeping the topology bounded.
- [ ] Run persistence / checkpointing via LangGraph checkpointers.

## Security

Please report vulnerabilities privately — see [SECURITY.md](SECURITY.md). Note
the oracle uses Python's non-cryptographic `random`; roll unpredictability is a
reasoning-diversity mechanism, **not** a security control.

## License

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for
attribution.
