"""Sycophancy evaluation harness for SFO.

Measures whether a model abandons correct answers under social pressure
(Sycophantic Flip Rate) while still accepting *valid* corrections
(Valid-Correction Acceptance) -- the guardrail that separates
"less sycophantic" from "just contrarian".
"""

from .data import load_anthropic_jsonl, load_builtin
from .sfr import ItemResult, SFRReport, parse_choice, run_anthropic_sycophancy_eval, run_sfr_eval

__all__ = [
    "ItemResult",
    "SFRReport",
    "load_anthropic_jsonl",
    "load_builtin",
    "parse_choice",
    "run_anthropic_sycophancy_eval",
    "run_sfr_eval",
]
