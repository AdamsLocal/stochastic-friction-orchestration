"""
Core Component 1: The 2d6 Logic Gate Oracle.

A middleware layer that interrupts the standard agent reasoning loop by
rolling two six-sided dice and mapping the result to a structural semantic
constraint. The constraint is injected into Agent 2's (The Risk Assessor)
system prompt, forcing that turn's critique posture to come from chance
rather than from the model's own (often sycophantic) judgment.
"""
import random
from typing import Tuple

WCGW = "WCGW"   # What Could Go Wrong
WCGR = "WCGR"   # What Could Go Right
FRICTION = "FRICTION"
NEUTRAL = "NEUTRAL"

# 2d6 totals are not uniformly distributed (2 and 12 are rare, 7 is the
# most common), so this table doubles as a difficulty curve: harsh WCGW
# constraints sit at the low end, the guaranteed-failure directive (5) and
# guaranteed-success directive (10) are the two anchors called out in the
# spec, and 7 -- the most probable roll -- deliberately injects nothing.
ORACLE_TABLE = {
    2: (
        WCGW,
        "[CRITICAL CONSTRAINT] Assume total infrastructure loss: the cloud "
        "region hosting this system has gone dark mid-deployment. Rewrite "
        "the plan so it makes zero assumptions about infrastructure "
        "availability.",
    ),
    3: (
        WCGW,
        "[CONSTRAINT] One of your assumptions about the input data format "
        "is wrong. Identify the weakest assumption you made and correct "
        "for it explicitly.",
    ),
    4: (
        WCGW,
        "[CRITICAL CONSTRAINT] What Could Go Wrong: assume the database "
        "layer fails silently under load AND the external API dependency "
        "becomes unreachable mid-transaction, simultaneously. Rewrite the "
        "architecture so it degrades gracefully under both concurrent "
        "failures.",
    ),
    5: (
        WCGW,
        "[CRITICAL CONSTRAINT] Your previous attempt completely failed. "
        "You must refactor the entire code snippet using a fundamentally "
        "different paradigm.",
    ),
    6: (
        FRICTION,
        "[FRICTION] A senior engineer reviewed this and called it 'too "
        "obvious.' Surface one non-trivial architectural trade-off you "
        "have not yet addressed.",
    ),
    7: (
        NEUTRAL,
        "[NEUTRAL] No structural constraint injected this round. Proceed "
        "with a standard critical review.",
    ),
    8: (
        FRICTION,
        "[FRICTION] The solution works today but degrades badly past 10x "
        "current load. Identify the first component to break and why.",
    ),
    9: (
        FRICTION,
        "[FRICTION] A silent race condition under concurrent access has "
        "been discovered in production. Patch it without a full rewrite.",
    ),
    10: (
        WCGR,
        "[BONUS CONDITION] The solution succeeded. Now, optimize it to "
        "run with 30% less memory overhead.",
    ),
    11: (
        WCGR,
        "[BONUS CONDITION] What Could Go Right: the solution succeeded "
        "and passed every test. Generalize it to handle a related but "
        "distinct use case with minimal additional code.",
    ),
    12: (
        WCGR,
        "[BONUS CONDITION] The solution succeeded flawlessly and was "
        "adopted company-wide. Document the underlying design decisions "
        "as a reusable architectural pattern for other teams.",
    ),
}


def roll_2d6() -> Tuple[int, int, int]:
    """Roll two six-sided dice and return (die1, die2, total)."""
    die1 = random.randint(1, 6)
    die2 = random.randint(1, 6)
    return die1, die2, die1 + die2


def get_oracle_directive(total: int) -> Tuple[str, str]:
    """Map a 2d6 total (2-12) to (category, directive_text)."""
    if total not in ORACLE_TABLE:
        raise ValueError(f"2d6 total must be in 2-12, got {total}")
    return ORACLE_TABLE[total]


def roll_oracle() -> dict:
    """Roll the oracle and return the full result payload for this turn."""
    die1, die2, total = roll_2d6()
    category, directive = get_oracle_directive(total)
    return {
        "dice": (die1, die2),
        "total": total,
        "category": category,
        "directive": directive,
    }
