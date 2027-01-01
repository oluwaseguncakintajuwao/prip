"""Tests for the questions sent to Claude and for the marking of its answers.

None of these tests contact Claude, so they are free and need no API key. A
stand-in library answers in its place.
"""

import json
from types import SimpleNamespace

import pytest

from prip.check import run_check, save
from prip.explain import Answer, cost, explain, find_questions, write_question
from prip.plant import make_cases
from prip.score import EXPECTED, new_numbers, score_explanations


@pytest.fixture(scope="module", params=[1, 2, 3])
def made(request, tmp_path_factory):
    """Make 49 cases, run the check and write the questions with the key hidden."""
    folder = tmp_path_factory.mktemp("data")
    make_cases(request.param, folder)
    key = folder / "answer_key.json"
    hidden = key.rename(folder / "hidden.json")
    save(run_check(folder / "cases"), folder / "results")
    questions = {c: write_question(folder, c, d) for c, d in find_questions(folder).items()}
    hidden.rename(key)
    return folder, questions, json.loads(key.read_text())


class StandIn:
    """Takes the place of Claude and always gives the same answer."""

    def __init__(self, **answer):
        self.answer = Answer(**answer)
        self.calls = 0
        self.messages = self

    def parse(self, **request):
        self.calls += 1
        usage = SimpleNamespace(input_tokens=1000, output_tokens=200)
        return SimpleNamespace(parsed_output=self.answer, usage=usage, stop_reason="end_turn")


DIVIDEND = {
    "explanation": "The F08 dividend is missing from the manager's books.",
    "cause": "missed_dividend",
    "fund": "F08",
    "entries": ["C9"],
    "action": "record_missing_entry",
}


def test_every_planted_error_is_asked_about_and_no_clean_month_is(made):
    _, questions, key = made
    assert set(questions) == {a["case"] for a in key if a["break"] != "clean"}


def test_questions_do_not_give_the_answer_away(made):
    _, questions, key = made
    for answer in key:
        if answer["break"] != "clean":
            question = questions[answer["case"]]
            assert answer["cause"] not in question
            assert answer["action"] not in question
            assert answer["break"] not in question
            assert answer["case"] not in question


def test_questions_stop_at_the_day_of_the_break(made):
    _, questions, key = made
    for answer in key:
        if answer["break"] == "clean":
            continue
        for line in questions[answer["case"]].splitlines():
            if line[:1] == "C" and line[1:2].isdigit():
                assert line.split(",")[3] <= answer["first_seen"]
            if line[:1] == "M" and line[1:2].isdigit():
                assert line.split(",")[2] <= answer["first_seen"]


def test_a_saved_answer_is_not_paid_for_twice(tmp_path):
    (tmp_path / "results").mkdir()
    claude = StandIn(**DIVIDEND)
    first = explain(claude, tmp_path, {"case_12": "evidence"})
    again = explain(claude, tmp_path, {"case_12": "evidence"})
    changed = explain(claude, tmp_path, {"case_12": "new evidence"})
    assert (len(first), len(again), len(changed)) == (1, 0, 1)
    assert claude.calls == 2


def test_cost(tmp_path):
    (tmp_path / "results").mkdir()
    new = explain(StandIn(**DIVIDEND), tmp_path, {"case_12": "evidence"})
    assert str(cost(new)) == "0.0002"


def mark(folder, answers):
    """Save made-up answers in the results folder and return the marks."""
    (folder / "results" / "explanations.json").write_text(json.dumps(answers))
    return score_explanations(folder)


def test_right_answers_get_full_marks(made):
    folder, questions, key = made
    answers = {}
    for a in key:
        if a["break"] != "clean":
            cause, action = EXPECTED.get(a["break"], ("not_enough_evidence", "ask_custodian"))
            answer = {"cause": cause, "action": action, "fund": a["fund"], "entries": []}
            answers[a["case"]] = {"question": questions[a["case"]], "answer": answer}
    marks = mark(folder, answers)
    assert len(marks) == 39
    assert {m["mark"] for m in marks} == {"Right"}


@pytest.mark.parametrize(
    "change, expected",
    [
        ({}, "Right"),
        ({"fund": "F07"}, "Partly right"),
        ({"action": "ask_custodian"}, "Partly right"),
        ({"cause": "missed_fee"}, "Wrong"),
        ({"entries": ["C99"]}, "Wrong"),  # an entry that does not exist
        ({"cause": "not_enough_evidence"}, "Left to a person"),
    ],
)
def test_case_12_marks(tmp_path, change, expected):
    make_cases(1, tmp_path)
    save(run_check(tmp_path / "cases"), tmp_path / "results")
    question = write_question(tmp_path, "case_12", find_questions(tmp_path)["case_12"])
    assert "C9,dividend,2026-11-12,2026-11-12,F08,0,812.82" in question
    answers = {"case_12": {"question": question, "answer": {**DIVIDEND, **change}}}
    marks = {m["case"]: m["mark"] for m in mark(tmp_path, answers)}
    assert marks.pop("case_12") == expected
    assert set(marks.values()) == {"Not asked"}


def test_answers_to_old_questions_are_not_marked(made):
    folder, questions, _ = made
    answers = {c: {"question": "an older question", "answer": DIVIDEND} for c in questions}
    assert {m["mark"] for m in mark(folder, answers)} == {"Not asked"}


def test_a_guess_without_evidence_is_wrong(made):
    """The guess is the true cause here, but nothing in the records shows it."""
    folder, questions, key = made
    answers = {}
    for a in key:
        if a["break"] == "N01":
            answer = {**DIVIDEND, "entries": []}
            answers[a["case"]] = {"question": questions[a["case"]], "answer": answer}
    marks = [m for m in mark(folder, answers) if m["break"] == "N01"]
    assert [m["mark"] for m in marks] == ["Wrong"] * 3


@pytest.mark.parametrize(
    "explanation, expected",
    [
        ("The F04 price is 0.20 too high.", []),
        ("0.2 x 2215 units gives about 443 USD.", ["443"]),
        ("Entry C9 on 2026-11-12 shows $1,812.82.", []),
    ],
)
def test_new_numbers(explanation, expected):
    evidence = "price,F04,83.6,83.4,0.2,0.2\n2026-11-30,F04,2215,83.60\nC9,dividend,F08,0,1812.82"
    assert new_numbers(evidence, explanation) == expected
