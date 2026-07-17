"""Shared state definition passed between nodes in the SFO graph."""

from typing import TypedDict


class SFOState(TypedDict):
    task: str
    builder_output: str
    risk_assessment: str
    oracle_roll: int
    oracle_dice: tuple[int, int]
    directive: str
    directive_category: str
    oracle_seed: int | None
    oracle_replay: bool
    oracle_replay_dice: list[tuple[int, int]]
    iteration: int
    max_iterations: int
    approved: bool
    history: list[dict]

