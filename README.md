# Stochastic Friction Orchestration (SFO)

An MVP orchestration framework that fights model sycophancy and
local-minima traps by injecting structural semantic constraints into a
bounded, two-agent LangGraph workflow at runtime.

## Core components

1. **2d6 Logic Gate Oracle** (`sfo/oracle.py`) -- rolls two six-sided dice
   each turn and maps the result (2-12) to a system-prompt constraint:
   `WCGW` (What Could Go Wrong), `WCGR` (What Could Go Right), or neutral
   friction. Roll 4 forces a dual-failure architecture constraint
   (database layer fails + external API breaks), roll 5 forces a
   full-paradigm rewrite, roll 10 forces a memory-optimization pass on a
   "successful" solution.
2. **Bounded Graph Topology** (`sfo/graph.py`) -- a rigid, directional
   3-node cycle (Builder -> Oracle -> Risk Assessor -> Builder) instead of
   a fully connected mesh. Agent 1 (The Builder) only ever receives
   feedback from Agent 2 (The Risk Assessor); Agent 2's review posture is
   entirely dictated by the oracle's roll, not by its own judgment.

## Setup

```bash
# 1. Install and start Ollama: https://ollama.com
ollama pull llama3   # or: ollama pull mistral

# 2. Install Python deps
pip install -r requirements.txt
```

## Run

```bash
python main.py "Design a rate limiter for a public API"
python main.py "Design a rate limiter" --model mistral --max-iterations 5
```

Everything runs against a local Ollama server, so no task context leaves
the machine.

## Project layout

```
main.py            CLI entry point, runs the compiled graph and prints the trace
sfo/oracle.py       2d6 dice roll + roll -> constraint mapping table
sfo/agents.py       Builder / Risk Assessor node implementations (ChatOllama)
sfo/graph.py        LangGraph StateGraph wiring the bounded topology
sfo/state.py        Shared TypedDict state passed between nodes
```
