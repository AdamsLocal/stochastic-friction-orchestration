"""
Stochastic Friction Orchestration (SFO) -- repo-root entry point.

This is a thin shim kept for convenience so the project can be run without
installing it:

    python main.py "Design a rate limiter for a public API"

The actual CLI lives in ``sfo/cli.py`` and is also installed as the ``sfo``
console script (see ``pyproject.toml``).

Prerequisites:
    1. Install and start Ollama: https://ollama.com
    2. Pull a model:  ollama pull llama3   (or: ollama pull mistral)
    3. pip install -r requirements.txt   (or: pip install -e .)
"""

from sfo.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
