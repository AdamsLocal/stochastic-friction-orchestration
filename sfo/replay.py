"""Deterministic oracle seeding and fail-closed trace replay."""

import hashlib
import json
import os
import random
from datetime import datetime, timezone
from pathlib import Path

from .oracle import oracle_from_dice, roll_oracle

TRACE_SCHEMA = "sfo.oracle-trace/1"


class ReplayTraceError(ValueError):
    """A trace is malformed, mismatched, or exhausted."""


def task_digest(task: str) -> str:
    return hashlib.sha256(task.encode("utf-8")).hexdigest()


def deterministic_rng(seed: int, iteration: int) -> random.Random:
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    if type(iteration) is not int or iteration < 0:
        raise ValueError("iteration must be a non-negative integer")
    material = f"sfo.oracle.v1\0{seed}\0{iteration}".encode()
    derived = int.from_bytes(hashlib.sha256(material).digest(), "big")
    return random.Random(derived)


def oracle_for_turn(
    *,
    iteration: int,
    seed: int | None = None,
    replay_dice: list[tuple[int, int]] | None = None,
) -> dict:
    if type(iteration) is not int or iteration < 0:
        raise ReplayTraceError("oracle iteration must be a non-negative integer")
    if replay_dice is not None:
        if iteration >= len(replay_dice):
            raise ReplayTraceError(f"oracle replay exhausted before iteration {iteration}")
        return oracle_from_dice(replay_dice[iteration])
    if seed is not None:
        return roll_oracle(deterministic_rng(seed, iteration))
    return roll_oracle()


def build_trace(task: str, seed: int | None, final_state: dict) -> dict:
    turns = []
    for entry in final_state.get("history", []):
        if entry.get("role") != "oracle":
            continue
        result = oracle_from_dice(tuple(entry["dice"]))
        if result["total"] != entry.get("total"):
            raise ReplayTraceError("history contains an inconsistent oracle total")
        turns.append(
            {
                "iteration": entry["iteration"],
                "dice": list(result["dice"]),
                "total": result["total"],
                "category": result["category"],
            }
        )
    return {
        "schema": TRACE_SCHEMA,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "task_sha256": task_digest(task),
        "seed": seed,
        "oracle_turns": turns,
        "outcome": {
            "approved": bool(final_state.get("approved")),
            "iterations": int(final_state.get("iteration", 0)),
        },
        "scope": "oracle sequence only; model output is not claimed deterministic",
    }


def save_trace(path: str | Path, trace: dict) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(trace, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)


def load_replay_trace(path: str | Path, task: str) -> tuple[list[tuple[int, int]], int]:
    try:
        trace = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ReplayTraceError(f"cannot read oracle trace: {error}") from error
    if not isinstance(trace, dict) or trace.get("schema") != TRACE_SCHEMA:
        raise ReplayTraceError(f"trace must use schema {TRACE_SCHEMA}")
    if trace.get("task_sha256") != task_digest(task):
        raise ReplayTraceError("trace task hash does not match the requested task")
    raw_turns = trace.get("oracle_turns")
    if not isinstance(raw_turns, list) or not raw_turns:
        raise ReplayTraceError("trace must contain at least one oracle turn")
    dice: list[tuple[int, int]] = []
    for expected_iteration, turn in enumerate(raw_turns):
        if not isinstance(turn, dict) or turn.get("iteration") != expected_iteration:
            raise ReplayTraceError("oracle turns must be contiguous and zero-indexed")
        raw_dice = turn.get("dice")
        if not isinstance(raw_dice, list) or len(raw_dice) != 2:
            raise ReplayTraceError("each oracle turn must contain two dice")
        pair = (raw_dice[0], raw_dice[1])
        try:
            result = oracle_from_dice(pair)
        except ValueError as error:
            raise ReplayTraceError(str(error)) from error
        if turn.get("total") != result["total"] or turn.get("category") != result["category"]:
            raise ReplayTraceError("trace oracle result does not match its dice")
        dice.append(pair)
    outcome = trace.get("outcome")
    if not isinstance(outcome, dict) or outcome.get("iterations") != len(dice):
        raise ReplayTraceError("trace outcome iteration count does not match oracle turns")
    return dice, len(dice)
