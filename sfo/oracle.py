"""Transparent 2d6 oracle with injectable randomness."""

import random
from typing import Protocol

WCGW = "WCGW"
WCGR = "WCGR"
FRICTION = "FRICTION"
NEUTRAL = "NEUTRAL"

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


class RandomSource(Protocol):
    def randint(self, a: int, b: int) -> int: ...


def roll_2d6(rng: RandomSource | None = None) -> tuple[int, int, int]:
    """Roll two dice from an explicit source, or the process RNG by default."""
    source = rng or random
    die1 = source.randint(1, 6)
    die2 = source.randint(1, 6)
    return die1, die2, die1 + die2


def get_oracle_directive(total: int) -> tuple[str, str]:
    if total not in ORACLE_TABLE:
        raise ValueError(f"2d6 total must be in 2-12, got {total}")
    return ORACLE_TABLE[total]


def oracle_from_dice(dice: tuple[int, int]) -> dict:
    if len(dice) != 2 or any(type(die) is not int or not 1 <= die <= 6 for die in dice):
        raise ValueError("oracle dice must contain exactly two integers in 1-6")
    total = dice[0] + dice[1]
    category, directive = get_oracle_directive(total)
    return {"dice": dice, "total": total, "category": category, "directive": directive}


def roll_oracle(rng: RandomSource | None = None) -> dict:
    die1, die2, _ = roll_2d6(rng)
    return oracle_from_dice((die1, die2))
