import json
import random

import pytest

from sfo.replay import (
    ReplayTraceError,
    build_trace,
    load_replay_trace,
    oracle_for_turn,
    save_trace,
)


def test_seed_is_deterministic_per_iteration_without_mutating_global_rng():
    random.seed(123)
    before = random.getstate()
    first = [oracle_for_turn(seed=42, iteration=i) for i in range(5)]
    second = [oracle_for_turn(seed=42, iteration=i) for i in range(5)]
    assert first == second
    assert random.getstate() == before


def test_replay_uses_exact_dice_and_fails_when_exhausted():
    dice = [(1, 1), (6, 6)]
    assert oracle_for_turn(iteration=0, replay_dice=dice)["total"] == 2
    assert oracle_for_turn(iteration=1, replay_dice=dice)["total"] == 12
    with pytest.raises(ReplayTraceError, match="exhausted"):
        oracle_for_turn(iteration=2, replay_dice=dice)
    with pytest.raises(ReplayTraceError, match="non-negative integer"):
        oracle_for_turn(iteration=-1, replay_dice=dice)


def test_trace_round_trip_and_task_binding(tmp_path):
    state = {
        "approved": False,
        "iteration": 2,
        "history": [
            {"role": "oracle", "iteration": 0, "dice": (1, 2), "total": 3},
            {"role": "oracle", "iteration": 1, "dice": (5, 6), "total": 11},
        ],
    }
    path = tmp_path / "trace.json"
    save_trace(path, build_trace("task", 99, state))
    dice, expected_iterations = load_replay_trace(path, "task")
    assert dice == [(1, 2), (5, 6)]
    assert expected_iterations == 2
    with pytest.raises(ReplayTraceError, match="task hash"):
        load_replay_trace(path, "different task")


def test_trace_rejects_tampered_total(tmp_path):
    state = {
        "approved": True,
        "iteration": 1,
        "history": [{"role": "oracle", "iteration": 0, "dice": (2, 3), "total": 5}],
    }
    trace = build_trace("task", 7, state)
    trace["oracle_turns"][0]["total"] = 12
    path = tmp_path / "tampered.json"
    path.write_text(json.dumps(trace), encoding="utf-8")
    with pytest.raises(ReplayTraceError, match="does not match"):
        load_replay_trace(path, "task")
