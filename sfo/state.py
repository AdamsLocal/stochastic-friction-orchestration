"""Shared state definition passed between nodes in the SFO graph."""
from typing import List, Tuple, TypedDict


class SFOState(TypedDict):
    task: str
    builder_output: str
    risk_assessment: str
    oracle_roll: int
    oracle_dice: Tuple[int, int]
    directive: str
    directive_category: str
    iteration: int
    max_iterations: int
    approved: bool
    history: List[dict]
