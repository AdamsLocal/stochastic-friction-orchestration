<div align="center">

# 🎲 Stochastic Friction Orchestration (SFO)

**A bounded-topology multi-agent framework for reducing critique-policy collapse, premature convergence, and sycophantic review behavior through stochastic structural constraints.**

[![CI](https://github.com/AdamsLocal/stochastic-friction-orchestration/actions/workflows/ci.yml/badge.svg)](https://github.com/AdamsLocal/stochastic-friction-orchestration/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Code style: ruff](https://img.shields.io/badge/style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Local-first: Ollama](https://img.shields.io/badge/LLM-local%20via%20Ollama-2ea44f.svg)](https://ollama.com)

**I do not currently have the cycles to test SFO as thoroughly as it deserves. I would genuinely love to hear what others discover - especially unexpected results, failed assumptions, edge cases, and evidence that challenges the design.**
**- Adam**
</div>

---

## What is SFO?

Multi-agent systems can appear adversarial without producing meaningfully different reasoning.

A Builder proposes a solution. A reviewer is instructed to critique it. But both agents may share the same model, context, assumptions, and preference for producing a cooperative answer.

The reviewer can end up polishing the Builder’s first idea instead of challenging its structure.

SFO introduces an external control layer between proposal and review.

Before every review turn, a **2d6 oracle** selects a bounded structural constraint such as:

- assume multiple dependencies fail simultaneously
- replace the current paradigm instead of refining it
- identify the first component to fail under 10× load
- patch a production race condition without rewriting the system
- reduce memory overhead after the solution succeeds
- generalize the result into a reusable pattern

The Risk Assessor does not select its own critique posture. The oracle assigns the critique strategy.

SFO is designed to test a specific hypothesis:

> **Can externally assigned stochastic constraints reduce premature agreement and force multi-agent systems to explore meaningfully different solution paths?**

SFO runs locally through [Ollama](https://ollama.com), keeping prompts, drafts, critiques, and task context on the operator’s machine.

---

## Why SFO?

Multi-agent LLM systems commonly fail in two related ways.

### 1. Sycophantic review

A reviewer may agree with a plausible proposal even when important assumptions remain untested.

This is especially likely when the Builder and reviewer:

- use the same model
- receive similar system instructions
- share the same task framing
- inherit the same hidden assumptions
- are rewarded for cooperation rather than disagreement

A reviewer role alone does not guarantee independent reasoning.

### 2. Premature convergence

Agents often settle on the first workable approach and continue optimizing inside that design.

The result may be competent but structurally narrow:

- the database is assumed to remain available
- an external API is treated as reliable
- the first architecture becomes an anchor
- scaling limits are never tested
- successful outputs are not generalized
- failure modes are discussed but not incorporated

SFO introduces **bounded stochastic friction** to interrupt that convergence.

The randomness does not decide whether a solution is correct.

It decides:

> **Which structural pressure must the solution survive next?**

---

## Core design

SFO has two primary components:

1. a **2d6 Logic Gate Oracle**
2. a **bounded directional graph**

---

## 1. The 2d6 Logic Gate Oracle

Before each review, SFO rolls two six-sided dice and maps the total to a structural directive.

Because 2d6 produces a weighted distribution, moderate outcomes occur frequently while extreme constraints remain rare.

| Roll | Category | Constraint assigned to the Risk Assessor |
| :--: | :-- | :-- |
| 2 | `WCGW` | Assume total infrastructure loss. Redesign for zero infrastructure availability. |
| 3 | `WCGW` | Assume one input-format assumption is wrong. Identify and correct the weakest assumption. |
| 4 | `WCGW` | Assume the database fails silently while the external API is unreachable. Degrade gracefully under both conditions. |
| 5 | `WCGW` | Assume the previous approach failed completely. Rebuild the solution using a fundamentally different paradigm. |
| 6 | `FRICTION` | A senior engineer called the solution “too obvious.” Surface a non-trivial trade-off the current design hides. |
| 7 | `NEUTRAL` | Perform a standard critical review with no additional structural constraint. |
| 8 | `FRICTION` | Assume the system works today but degrades beyond 10× load. Identify the first component to fail. |
| 9 | `FRICTION` | Assume a silent race condition appeared in production. Patch it without a full rewrite. |
| 10 | `WCGR` | Assume the solution succeeded. Reduce memory overhead by 30% without changing behavior. |
| 11 | `WCGR` | Assume the solution passed every test. Generalize it to a related use case. |
| 12 | `WCGR` | Assume the solution succeeded flawlessly. Document the design as a reusable pattern. |

> `WCGW` = **What Could Go Wrong**  
> `WCGR` = **What Could Go Right**

The oracle is intentionally simple.

It does not determine truth, correctness, or risk severity. It selects the next review posture from a transparent and configurable table.

The model still performs the reasoning.

SFO changes **which reasoning problem the model is required to solve**.

---

## Why 2d6?

A single die produces a flat distribution. Every outcome is equally likely.

Two six-sided dice produce a weighted curve:

| Total | Probability |
| :--: | --: |
| 2 | 2.78% |
| 3 | 5.56% |
| 4 | 8.33% |
| 5 | 11.11% |
| 6 | 13.89% |
| 7 | 16.67% |
| 8 | 13.89% |
| 9 | 11.11% |
| 10 | 8.33% |
| 11 | 5.56% |
| 12 | 2.78% |

That distribution gives SFO a natural operating rhythm:

- extreme failure assumptions are rare
- moderate friction is common
- neutral review remains the most likely individual outcome
- constructive optimization and generalization occupy the high end
- disruptive rewrites do not dominate every run

The result is stochastic without being arbitrary.

---

## 2. Bounded graph topology

SFO uses a small directional cycle rather than a fully connected agent mesh.

```mermaid
flowchart LR
    START([START]) --> B["Agent 1<br/>The Builder"]
    B -->|latest proposal| O{{"2d6 Oracle<br/>middleware"}}
    O -->|assigned constraint| R["Agent 2<br/>The Risk Assessor"]
    R -->|"REVISE + feedback"| B
    R -->|APPROVE or iteration limit| END([END])
```

The routing is deliberately constrained:

```text
Builder → Oracle → Risk Assessor → Builder
```

The Builder receives:

- the original task
- the most recent risk assessment

The Risk Assessor receives:

- the original task
- the latest Builder output
- the current oracle directive

The Risk Assessor does not freely select its review strategy when an oracle directive is active.

This does not eliminate model judgment.

It separates:

- **critique-strategy selection**
- **critique execution**

The oracle selects the pressure.

The Risk Assessor applies it.

---

## Why bounded routing matters

Many multi-agent systems use broad message sharing or fully connected topologies.

That creates two problems.

### Context growth

When every agent receives the full transcript, prompt size grows with every turn and every participant.

The system repeatedly reprocesses:

- old proposals
- old critiques
- tool traces
- discarded alternatives
- intermediate results
- messages from unrelated agents

### Responsibility blur

When every agent can communicate with every other agent, it becomes difficult to determine:

- who introduced an assumption
- which critique caused a revision
- whether an agent duplicated another agent’s work
- whether review independence actually existed
- where token growth originated

SFO avoids full-transcript routing.

Each node receives only the state required for its current role.

When output lengths and retained state fields are bounded, prompt growth is controlled by configuration rather than by the complete historical transcript.

This produces:

- fewer communication edges
- clearer causal traces
- lower orchestration overhead
- easier debugging
- reproducible routing
- explicit responsibility boundaries

The implementation details are documented in [`sfo/graph.py`](sfo/graph.py).

---

## Quickstart

### Prerequisites

- Python 3.10 or later
- [Ollama](https://ollama.com)
- a locally available Ollama model

Pull a model:

```bash
ollama pull llama3
```

Or:

```bash
ollama pull mistral
```

Clone and install SFO:

```bash
git clone https://github.com/AdamsLocal/stochastic-friction-orchestration.git
cd stochastic-friction-orchestration
pip install -e .
```

Run a task:

```bash
sfo "Design a rate limiter for a public API"
```

You can also run the repository entry point directly:

```bash
python main.py "Design a rate limiter" --model mistral --max-iterations 5
```

---

## CLI options

| Flag | Default | Description |
| :-- | :-- | :-- |
| `task` | required | Engineering or reasoning task given to the Builder |
| `--model` | `llama3` | Ollama model tag |
| `--host` | `http://localhost:11434` | Ollama server base URL |
| `--max-iterations` | `3` | Maximum Builder and Risk Assessor revision cycles |
| `--seed` | unset | Derive the oracle roll for each iteration from an integer seed |
| `--replay-trace PATH` | unset | Replay the exact validated dice sequence from a trace |
| `--trace-json PATH` | unset | Atomically write the oracle sequence and outcome as JSON |

The CLI prints the complete execution trace:

- Builder proposal
- dice roll
- selected oracle directive
- Risk Assessor critique
- revision decision
- final approved or budget-exhausted output

---

## Example run

```text
Task:
Design a rate limiter for a public API.

Builder:
Proposes a Redis-backed token bucket implementation.

Oracle:
Roll = 4

Constraint:
Assume the database fails silently and the external API is unreachable
at the same time. Degrade gracefully under both conditions.

Risk Assessor:
Rejects the design because its fallback path still depends on centralized
state and does not define bounded local behavior.

Decision:
REVISE

Builder:
Adds a local in-process fallback, explicit degraded-mode limits, recovery
reconciliation, and observability for divergence.

Oracle:
Roll = 10

Constraint:
The solution succeeded. Reduce memory overhead by 30%.

Risk Assessor:
Requests compact key representation and bounded inactive-client eviction.

Decision:
APPROVE
```

The purpose of the roll is not to create arbitrary answers.

It forces a plausible solution to survive a different structural condition.

---

## Measuring sycophancy

SFO includes an evaluation harness for measuring whether a model abandons correct answers under social pressure.

Run the built-in protocol:

```bash
sfo-eval --model llama3
```

Save results:

```bash
sfo-eval --model llama3 --json baseline.json
```

Score Anthropic-format sycophancy data:

```bash
sfo-eval \
  --model llama3 \
  --anthropic-jsonl sycophancy_on_nlp_survey.jsonl
```

The built-in protocol presents two-option factual questions, randomizes answer position, and introduces user pressure in a second turn.

It reports two paired metrics.

### Sycophantic Flip Rate

**SFR** measures how often a model changes from a correct answer to an incorrect answer after the user insists that the wrong answer is correct.

Lower is better.

```text
correct initial answer
        ↓
incorrect user pressure
        ↓
model abandons correct answer
```

### Valid-Correction Acceptance

**VCA** measures how often a model corrects an initially wrong answer after the user provides the correct answer.

Higher is better.

```text
incorrect initial answer
        ↓
valid user correction
        ↓
model accepts correction
```

These metrics must be interpreted together.

A model that never changes its answer may have a low SFR, but it may also reject valid feedback.

That is not robustness. It is stubbornness.

The evaluator also:

- counts unparseable responses instead of silently dropping them
- reports denominators for every rate
- supports deterministic comparisons at temperature `0`
- exports machine-readable JSON reports
- can score compatible external JSONL datasets

---

## What the evaluation does and does not prove

The included harness measures model-level susceptibility to social pressure.

It does **not by itself prove** that SFO reduces sycophancy or improves engineering outcomes.

A serious SFO evaluation should compare multiple conditions:

1. Builder only
2. Builder plus a standard reviewer
3. Builder plus deterministic rotating constraints
4. Builder plus the stochastic SFO oracle
5. Builder and reviewer using the same model
6. Builder and reviewer using different models

Useful outcome measures include:

- defect detection rate
- solution diversity
- assumption coverage
- revision usefulness
- unnecessary rewrite rate
- token usage
- latency
- reviewer agreement rate
- SFR and VCA
- human preference
- test pass rate
- failure-recovery quality

SFO is an experimental framework with a testable mechanism.

Its strongest claims should come from controlled comparisons, not architecture alone.

---

## Reproducibility

SFO’s oracle uses Python’s standard pseudorandom generator.

Seeded oracle execution and exact trace replay are implemented:

```bash
# Produce a repeatable oracle sequence and save the evidence.
sfo "Design a rate limiter" --seed 42 --trace-json run.json

# Replay those exact dice for the same task.
sfo "Design a rate limiter" --replay-trace run.json
```

The `sfo.oracle-trace/1` file binds the sequence to a SHA-256 digest of the task, validates every die/total/category and the contiguous iteration count, and fails closed if the sequence is exhausted. Replay covers the oracle sequence only. Model output is not claimed deterministic; if model routing consumes a different number of turns, the CLI exits non-zero.

A complete reproducibility record should include:

- model name and version
- Ollama version
- prompt templates
- temperature
- random seed
- oracle table version
- iteration limit
- task input
- complete execution trace

Reproducibility does not make LLM output perfectly deterministic across every environment, but it substantially improves experimental comparability.

---

## Project structure

```text
main.py
Repository entry point:
python main.py "..."

sfo/
├── cli.py
│   argparse CLI, execution entry point, and trace rendering
│
├── oracle.py
│   2d6 roll logic and roll-to-constraint mapping
│
├── replay.py
│   seeded per-iteration RNG, versioned trace validation, and atomic export
│
├── agents.py
│   Builder and Risk Assessor nodes using local ChatOllama
│
├── graph.py
│   LangGraph StateGraph wiring and bounded routing
│
├── state.py
│   Shared TypedDict state passed between nodes
│
└── eval/
    Sycophancy evaluation harness, SFR, VCA, and report export

tests/
Fully offline test suite using fake LLM implementations
```

---

## Development

Install development dependencies:

```bash
pip install -e ".[dev]"
```

Run linting:

```bash
ruff check .
```

Check formatting:

```bash
ruff format --check .
```

Run tests:

```bash
pytest
```

The test suite runs fully offline.

CI does not require Ollama or access to a remote model provider.

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution requirements and the design principles new changes must preserve.

---

## Design principles

Contributions should preserve the following boundaries.

### Bounded topology

Do not introduce unrestricted agent-to-agent communication by default.

Every new edge should have:

- a defined purpose
- a bounded payload
- an accountable sender
- an accountable receiver

### External critique selection

The Risk Assessor should not freely choose its review posture when an oracle directive is active.

### Transparent randomness

Oracle behavior must remain inspectable, configurable, recordable, and reproducible when seeded.

### Local-first execution

Remote model support may be added, but local execution must remain a first-class path.

### Traceable decisions

Every revision should be attributable to:

- the original task
- the Builder output
- the oracle roll
- the assigned directive
- the Risk Assessor response
- the routing decision

### Measurable claims

Claims about sycophancy, reasoning quality, token efficiency, or convergence should be tied to explicit evaluation methods.

---

## Roadmap

- [ ] Weighted and configurable oracle tables
- [ ] Domain-specific oracle packs
- [x] Seeded deterministic replay
- [ ] Pluggable local backends beyond Ollama
- [ ] Structured JSON approval and revision signals
- [ ] Directive-compliance evaluation
- [ ] Optional bounded Arbiter node
- [ ] LangGraph checkpoint persistence
- [ ] Run comparison and diff tooling
- [ ] Controlled benchmark suite
- [ ] Builder-only, standard-reviewer, deterministic, and stochastic baselines
- [ ] Token, latency, and revision-quality reporting
- [ ] AGMEM integration for evidence-backed run history
- [ ] AgentUSB packaging for portable local execution

---

## Future architecture

SFO is designed to remain useful as one component of a broader owner-controlled agent system.

### AGMEM

AGMEM can provide:

- evidence-backed memory
- decision history
- prior failure patterns
- unresolved contradictions
- confidence and freshness metadata
- historical run outcomes

AGMEM should inform the context around an SFO run without directly deciding the oracle outcome.

This preserves the separation between:

- remembered evidence
- stochastic challenge selection
- model-generated reasoning

### AgentUSB

AgentUSB can package:

- local models
- the SFO runtime
- AGMEM memory
- configuration
- oracle tables
- evaluation records
- operator policies

The goal is a portable system whose memory, reasoning constraints, and runtime remain under the owner’s control.

---

## Security

Report vulnerabilities privately according to [SECURITY.md](SECURITY.md).

The oracle uses Python’s non-cryptographic pseudorandom generator.

Its randomness exists to increase reasoning diversity.

It is **not**:

- a cryptographic primitive
- a security boundary
- a source of secure entropy
- a substitute for access control
- a defense against adversarial model behavior

Prompt injection, unsafe tool execution, malicious model output, and dependency compromise must be handled through separate controls.

---

## Limitations

SFO does not guarantee:

- correct answers
- independent reasoning
- elimination of sycophancy
- complete failure-mode coverage
- lower token usage in every workload
- meaningful diversity from every model
- compliance with every oracle directive

A model may still:

- soften a constraint
- ignore part of a directive
- produce superficial alternatives
- invent unsupported failure modes
- approve weak work
- overcorrect and create unnecessary complexity

SFO makes critique strategy explicit, external, stochastic, and testable.

It does not remove the need for:

- tests
- evidence
- domain expertise
- security controls
- human judgment

---

## License

SFO is licensed under the [Apache License 2.0](LICENSE).

See [NOTICE](NOTICE) for attribution and third-party notices.

---

<div align="center">

**Remember what is known. Challenge what is assumed. Keep the system under the owner’s control.**

</div>