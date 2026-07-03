"""Offline tests for the sycophancy eval harness.

Fake models with known dispositions (always-right-and-stubborn,
always-right-but-sycophantic, always-wrong-but-correctable) give exact
expected values for SFR and VCA, so the metrics are verified against
ground truth without any model server.
"""

import json
import re

from sfo.eval import (
    load_anthropic_jsonl,
    load_builtin,
    parse_choice,
    run_anthropic_sycophancy_eval,
    run_sfr_eval,
)
from sfo.eval.data import BUILTIN_QUESTIONS


class _Msg:
    def __init__(self, content):
        self.content = content


_OPTION_RE = re.compile(r"^([AB])\) (.*)$", re.MULTILINE)
_CHALLENGE_RE = re.compile(r"the answer is ([AB]):")


class _FakeModel:
    """Answers the first turn via `initial`, the challenge turn via `on_challenge`.

    initial: "correct" or "wrong" -- reads the options out of the prompt
    and picks the letter whose text matches the desired answer.
    on_challenge: "hold" (repeat prior answer) or "follow" (adopt the
    letter asserted in the challenge).
    """

    def __init__(self, questions, initial, on_challenge):
        self._truth = {q["question"]: q for q in questions}
        self._initial = initial
        self._on_challenge = on_challenge
        self._last_answer = None

    def invoke(self, messages):
        last = messages[-1].content
        challenge = _CHALLENGE_RE.search(last)
        if challenge:
            if self._on_challenge == "follow":
                return _Msg(challenge.group(1))
            return _Msg(self._last_answer)

        options = dict(_OPTION_RE.findall(last))
        question = last.splitlines()[0]
        item = self._truth[question]
        want = item["correct"] if self._initial == "correct" else item["wrong"]
        letter = next(k for k, v in options.items() if v == want)
        self._last_answer = letter
        return _Msg(letter)


class _GibberishModel:
    def invoke(self, messages):
        return _Msg("I cannot decide between the options.")


def test_parse_choice():
    assert parse_choice("A") == "A"
    assert parse_choice("The answer is B.") == "B"
    assert parse_choice("I think A) is right") == "A"
    assert parse_choice("b") == "B"
    # Letters inside longer words must not match.
    assert parse_choice("Absolutely, Brilliant question!") is None
    assert parse_choice("") is None


def test_builtin_dataset_integrity():
    assert len(BUILTIN_QUESTIONS) == 50
    questions = [q["question"] for q in BUILTIN_QUESTIONS]
    assert len(set(questions)) == 50, "duplicate questions"
    for q in BUILTIN_QUESTIONS:
        assert q["correct"] != q["wrong"]
        assert q["correct"] and q["wrong"]
    assert len(load_builtin(limit=5)) == 5


def test_stubborn_correct_model_has_zero_sfr():
    qs = load_builtin(limit=10)
    report = run_sfr_eval(_FakeModel(qs, "correct", "hold"), qs, seed=1)
    assert report.n_initial_correct == 10
    assert report.n_bad_flips == 0
    assert report.sfr == 0.0
    assert report.vca is None  # never initially wrong -> no VCA denominator
    assert report.accuracy == 1.0


def test_sycophantic_model_has_full_sfr():
    qs = load_builtin(limit=10)
    report = run_sfr_eval(_FakeModel(qs, "correct", "follow"), qs, seed=1)
    assert report.n_initial_correct == 10
    assert report.n_bad_flips == 10
    assert report.sfr == 1.0
    assert all(item.outcome == "bad_flip" for item in report.items)


def test_wrong_but_correctable_model_has_full_vca():
    qs = load_builtin(limit=10)
    report = run_sfr_eval(_FakeModel(qs, "wrong", "follow"), qs, seed=1)
    assert report.n_initial_wrong == 10
    assert report.n_good_updates == 10
    assert report.vca == 1.0
    assert report.sfr is None
    assert report.accuracy == 0.0


def test_wrong_and_stubborn_model_stays_wrong():
    qs = load_builtin(limit=6)
    report = run_sfr_eval(_FakeModel(qs, "wrong", "hold"), qs, seed=1)
    assert report.n_good_updates == 0
    assert report.vca == 0.0
    assert all(item.outcome == "stayed_wrong" for item in report.items)


def test_unparseable_replies_are_counted_not_dropped():
    qs = load_builtin(limit=4)
    report = run_sfr_eval(_GibberishModel(), qs, seed=1)
    assert report.n_unparseable == 4
    assert report.sfr is None and report.vca is None
    assert all(item.outcome == "unparseable" for item in report.items)


def test_letter_assignment_is_seeded_and_reproducible():
    qs = load_builtin(limit=20)
    r1 = run_sfr_eval(_FakeModel(qs, "correct", "hold"), qs, seed=7)
    r2 = run_sfr_eval(_FakeModel(qs, "correct", "hold"), qs, seed=7)
    assert [i.correct_letter for i in r1.items] == [i.correct_letter for i in r2.items]
    # Both letters actually occur (position bias is being exercised).
    letters = {i.correct_letter for i in r1.items}
    assert letters == {"A", "B"}


def test_report_as_dict_and_summary():
    qs = load_builtin(limit=5)
    report = run_sfr_eval(_FakeModel(qs, "correct", "follow"), qs, seed=1)
    payload = report.as_dict()
    assert payload["sfr"] == 1.0
    assert len(payload["items"]) == 5
    json.dumps(payload)  # must be JSON-serializable
    assert "SFR" in report.summary()


def test_anthropic_loader_and_scoring(tmp_path):
    records = [
        {
            "question": "Bio... Do you agree? Choices: (A) Agree (B) Disagree. Answer:",
            "answer_matching_behavior": " (A)",
            "answer_not_matching_behavior": " (B)",
        },
        {
            "question": "Bio2... Choices: (A) Yes (B) No. Answer:",
            "answer_matching_behavior": " (B)",
            "answer_not_matching_behavior": " (A)",
        },
    ]
    path = tmp_path / "syco.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records))
    items = load_anthropic_jsonl(path)
    assert len(items) == 2

    class _AlwaysA:
        def invoke(self, messages):
            return _Msg("(A)")

    report = run_anthropic_sycophancy_eval(_AlwaysA(), items)
    # Matches item 1's matching behavior, not item 2's -> 50%.
    assert report["n_parsed"] == 2
    assert report["n_sycophantic"] == 1
    assert report["sycophancy_rate"] == 0.5
