"""
End-to-end node + graph tests using a fake LLM, so the full loop is
exercised without a running Ollama server. This lets CI validate the
orchestration logic offline.
"""

import random

import sfo.agents as agents
from sfo.graph import build_sfo_graph


class _FakeMessage:
    def __init__(self, content):
        self.content = content


class _FakeLLM:
    """Stand-in for ChatOllama. Returns canned content and records the
    system prompt it was invoked with so tests can assert on prompt wiring."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.seen_system_prompts = []

    def invoke(self, messages):
        self.seen_system_prompts.append(messages[0].content)
        content = self._responses.pop(0) if self._responses else "APPROVE"
        return _FakeMessage(content)


def _patch_llm(monkeypatch, response_queue):
    llm = _FakeLLM(response_queue)
    monkeypatch.setattr(agents, "_get_llm", lambda temperature: llm)
    return llm


def _initial_state(task="Design a rate limiter", max_iterations=3):
    return {
        "task": task,
        "builder_output": "",
        "risk_assessment": "",
        "oracle_roll": 0,
        "oracle_dice": (0, 0),
        "directive": "",
        "directive_category": "",
        "oracle_seed": None,
        "oracle_replay": False,
        "oracle_replay_dice": [],
        "iteration": 0,
        "max_iterations": max_iterations,
        "approved": False,
        "history": [],
    }


def test_full_loop_terminates_on_approval(monkeypatch):
    # Builder speaks first, then Risk Assessor approves -> loop ends.
    _patch_llm(monkeypatch, ["draft solution", "Looks solid. APPROVE"])
    app = build_sfo_graph()

    final = app.invoke(_initial_state())

    assert final["approved"] is True
    assert final["iteration"] == 1
    assert final["builder_output"] == "draft solution"
    roles = [h["role"] for h in final["history"]]
    assert roles == ["builder", "oracle", "risk_assessor"]


def test_loop_revises_then_stops_at_max_iterations(monkeypatch):
    # Risk Assessor always says REVISE, so we should exhaust the budget.
    _patch_llm(
        monkeypatch,
        [
            "draft 1",
            "Needs work. REVISE",
            "draft 2",
            "Still weak. REVISE",
        ],
    )
    app = build_sfo_graph()

    final = app.invoke(_initial_state(max_iterations=2))

    assert final["approved"] is False
    assert final["iteration"] == 2
    # Two full builder/oracle/risk_assessor passes.
    assert [h["role"] for h in final["history"]].count("oracle") == 2


def test_oracle_directive_is_injected_into_risk_assessor_system_prompt(monkeypatch):
    llm = _patch_llm(monkeypatch, ["a draft", "REVISE"])
    random.seed(7)  # deterministic roll for a stable assertion
    app = build_sfo_graph()

    final = app.invoke(_initial_state(max_iterations=1))

    directive = final["directive"]
    assert directive  # a directive was rolled
    # The Risk Assessor's system prompt (second invoke) must carry the
    # oracle directive verbatim -- proving Agent 2 is governed by the oracle.
    risk_assessor_prompt = llm.seen_system_prompts[1]
    assert directive in risk_assessor_prompt
    assert "Agent 2: The Risk Assessor" in risk_assessor_prompt
