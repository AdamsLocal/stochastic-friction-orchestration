# Contributing to SFO

Thanks for your interest in improving Stochastic Friction Orchestration!
This document explains how to get set up and what we expect from
contributions.

## Code of Conduct

This project is governed by our [Code of Conduct](CODE_OF_CONDUCT.md). By
participating, you are expected to uphold it. Please report unacceptable
behavior as described there.

## Development setup

SFO targets **Python 3.10+** and runs its models locally through
[Ollama](https://ollama.com).

```bash
# 1. Clone and enter the repo
git clone https://github.com/AdamsLocal/stochastic-friction-orchestration.git
cd stochastic-friction-orchestration

# 2. Create a virtual environment
python -m venv .venv && source .venv/bin/activate

# 3. Install the project with dev tooling
pip install -e ".[dev]"

# 4. (Optional, only for end-to-end runs) pull a model
ollama pull llama3
```

## Running checks

All of these must pass before a PR can be merged — CI runs the same
commands on Python 3.10, 3.11, and 3.12.

```bash
ruff check .            # lint
ruff format --check .   # formatting
pytest                  # tests
```

The test suite is **fully offline**: node/graph tests use a fake LLM, so
you do **not** need Ollama running to develop or to pass CI. Reserve
Ollama for manual end-to-end runs.

To auto-fix lint and formatting locally:

```bash
ruff check --fix .
ruff format .
```

## Making a change

1. Open an issue first for anything non-trivial so we can align on the
   approach.
2. Create a feature branch off `main`.
3. Add or update tests for your change. Because the design goal of SFO is
   *deterministic, bounded orchestration*, please keep new tests offline
   and seed `random` where a specific roll matters.
4. Update `CHANGELOG.md` under the **Unreleased** section.
5. Open a pull request and fill out the template.

## Design principles

Keep these in mind — they are the reason the project exists:

- **The topology stays bounded.** Do not add edges that turn the
  Builder→Oracle→Risk-Assessor cycle back into a fully connected mesh.
  The Builder must only ever receive feedback from the Risk Assessor.
- **The oracle governs the Risk Assessor, not the reverse.** Agent 2's
  review posture comes from the 2d6 roll, never from its own preference.
- **Everything runs locally by default.** Don't introduce hard
  dependencies on hosted inference providers; task context must be able
  to stay on the user's machine.

## Commit messages

Use clear, imperative subject lines (e.g. "Add reducer for history
state"). Reference issues where relevant (`Closes #12`).

## License

By contributing, you agree that your contributions will be licensed under
the [Apache License 2.0](LICENSE) that covers the project.
