"""
Core Component 2: Bounded Graph Topology.

Standard multi-agent frameworks default to a fully connected mesh: every
agent can message every other agent, and most implementations feed each
agent the accumulated transcript of the whole conversation so it can "see"
what everyone else said. For N agents that is O(N^2) potential
communication edges, and per-call prompt size grows with the total number
of messages exchanged across the *entire* mesh, not just the messages
relevant to that one agent -- it gets worse every round, for every agent.

This module instead wires a rigid, directional 3-node cycle:

    START -> builder -> oracle -> risk_assessor --+
                ^                                  |
                |         (loop while not approved)|
                +----------------------------------+
                                  |
                                 END (once approved / max_iterations hit)

Only two directed content edges exist:
  * builder -> oracle -> risk_assessor  (Agent 1's output, gated by chance)
  * risk_assessor -> builder            (Agent 2's feedback -- the ONLY
                                          channel Agent 1 ever reads from)

Agent 1 never talks to Agent 2 except through that single feedback edge,
and never sees the oracle's roll directly. Agent 2 never talks to Agent 1
except through that same edge, and its review posture is dictated by the
oracle node rather than by conversation history. Because each node
receives only the specific fields it needs (state["task"], the latest
builder_output, the latest risk_assessment) instead of a full N-agent
transcript, prompt size per call stays roughly constant across
iterations -- O(1) per turn -- instead of growing O(N) or O(N^2) per turn
the way it would in a fully connected mesh where every agent re-reads
everyone else's history every round.
"""

from langgraph.graph import END, START, StateGraph

from .agents import builder_node, oracle_node, risk_assessor_node
from .state import SFOState


def _route_after_assessment(state: SFOState) -> str:
    """The single branch point in the graph: loop feedback back to Agent 1,
    or terminate. Even here, topology stays bounded -- this can only ever
    point at `builder` or `END`, never at the oracle or at Agent 2 itself."""
    if state.get("approved"):
        return END
    if state.get("iteration", 0) >= state.get("max_iterations", 3):
        return END
    return "builder"


def build_sfo_graph():
    """Assemble and compile the bounded-topology SFO graph."""
    graph = StateGraph(SFOState)

    graph.add_node("builder", builder_node)
    graph.add_node("oracle", oracle_node)
    graph.add_node("risk_assessor", risk_assessor_node)

    graph.add_edge(START, "builder")
    graph.add_edge("builder", "oracle")
    graph.add_edge("oracle", "risk_assessor")
    graph.add_conditional_edges(
        "risk_assessor",
        _route_after_assessment,
        {"builder": "builder", END: END},
    )

    return graph.compile()
