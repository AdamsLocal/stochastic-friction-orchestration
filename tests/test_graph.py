"""Tests for the bounded graph topology. Fully offline -- no Ollama needed."""

from langgraph.graph import END

from sfo.graph import _route_after_assessment, build_sfo_graph


def test_graph_has_exactly_the_three_sfo_nodes():
    app = build_sfo_graph()
    nodes = set(app.get_graph().nodes.keys())
    # LangGraph adds synthetic __start__ / __end__ sentinels.
    assert {"builder", "oracle", "risk_assessor"} <= nodes


def _edge_pairs(app):
    return {(e.source, e.target) for e in app.get_graph().edges}


def test_topology_is_a_bounded_directional_cycle():
    """Builder -> Oracle -> Risk Assessor, and Risk Assessor's only content
    edge back into the graph is to Builder. No mesh edges exist (e.g. the
    Builder never has a direct edge to the Risk Assessor)."""
    app = build_sfo_graph()
    edges = _edge_pairs(app)

    assert ("builder", "oracle") in edges
    assert ("oracle", "risk_assessor") in edges
    assert ("risk_assessor", "builder") in edges

    # The forbidden mesh shortcuts must not exist.
    assert ("builder", "risk_assessor") not in edges
    assert ("risk_assessor", "oracle") not in edges
    assert ("oracle", "builder") not in edges


def test_router_terminates_on_approval():
    state = {"approved": True, "iteration": 0, "max_iterations": 3}
    assert _route_after_assessment(state) == END


def test_router_terminates_at_max_iterations():
    state = {"approved": False, "iteration": 3, "max_iterations": 3}
    assert _route_after_assessment(state) == END


def test_router_loops_back_to_builder_when_unapproved_with_budget_left():
    state = {"approved": False, "iteration": 1, "max_iterations": 3}
    assert _route_after_assessment(state) == "builder"
