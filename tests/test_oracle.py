"""Tests for the 2d6 Logic Gate Oracle. Fully offline -- no Ollama needed."""

import random

import pytest

from sfo.oracle import (
    NEUTRAL,
    ORACLE_TABLE,
    WCGR,
    WCGW,
    get_oracle_directive,
    roll_2d6,
    roll_oracle,
)


def test_table_covers_every_2d6_total():
    assert set(ORACLE_TABLE.keys()) == set(range(2, 13))


def test_roll_4_is_dual_failure_wcgw_constraint():
    category, directive = get_oracle_directive(4)
    assert category == WCGW
    assert "database layer fails" in directive
    assert "external API dependency" in directive
    assert "concurrent failures" in directive


def test_roll_5_exact_paradigm_rewrite_text():
    category, directive = get_oracle_directive(5)
    assert category == WCGW
    assert directive == (
        "[CRITICAL CONSTRAINT] Your previous attempt completely failed. "
        "You must refactor the entire code snippet using a fundamentally "
        "different paradigm."
    )


def test_roll_10_exact_wcgr_memory_text():
    category, directive = get_oracle_directive(10)
    assert category == WCGR
    assert directive == (
        "[BONUS CONDITION] The solution succeeded. Now, optimize it to "
        "run with 30% less memory overhead."
    )


def test_roll_7_is_neutral():
    category, _ = get_oracle_directive(7)
    assert category == NEUTRAL


@pytest.mark.parametrize("bad_total", [1, 0, 13, -3, 100])
def test_out_of_range_total_raises(bad_total):
    with pytest.raises(ValueError):
        get_oracle_directive(bad_total)


def test_roll_2d6_bounds_and_sum():
    for _ in range(500):
        d1, d2, total = roll_2d6()
        assert 1 <= d1 <= 6
        assert 1 <= d2 <= 6
        assert total == d1 + d2
        assert 2 <= total <= 12


def test_roll_oracle_payload_shape():
    result = roll_oracle()
    assert set(result) == {"dice", "total", "category", "directive"}
    d1, d2 = result["dice"]
    assert result["total"] == d1 + d2
    assert result["category"] in {WCGW, WCGR, "FRICTION", NEUTRAL}
    # directive must match the table entry for the rolled total
    assert (result["category"], result["directive"]) == ORACLE_TABLE[result["total"]]


def test_roll_oracle_is_seedable_for_reproducibility():
    random.seed(42)
    first = roll_oracle()
    random.seed(42)
    second = roll_oracle()
    assert first == second
