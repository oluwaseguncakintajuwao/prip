"""Tests for the review step. The typed answers are supplied by the tests."""

import json

import pytest

from prip.check import run_check, save
from prip.explain import find_questions, write_question
from prip.plant import make_cases
from prip.review import load_reviews, review_all
from prip.score import print_explanations

ANSWER = {
    "explanation": "The F08 dividend is missing.",
    "cause": "missed_dividend",
    "fund": "F08",
    "entries": ["C9"],
    "action": "record_missing_entry",
}


@pytest.fixture
def data(tmp_path):
    """Test months with a saved answer for case 12 and case 1."""
    make_cases(1, tmp_path)
    save(run_check(tmp_path / "cases"), tmp_path / "results")
    days = find_questions(tmp_path)
    saved = {
        case: {"question": write_question(tmp_path, case, days[case]), "answer": ANSWER}
        for case in ("case_01", "case_12")
    }
    (tmp_path / "results" / "explanations.json").write_text(json.dumps(saved))
    return tmp_path


def typed(monkeypatch, *replies):
    """Pretend that these replies are typed, one after the other."""
    replies = iter(replies)
    monkeypatch.setattr("builtins.input", lambda _: next(replies))


def test_accept_and_edit(data, monkeypatch):
    typed(monkeypatch, "a", "e", "It names the wrong amount.", "The dividend was $812.82.")
    assert review_all(data, "Olu") == 2
    reviews = load_reviews(data)
    assert reviews["case_01"]["decision"] == "accepted"
    assert reviews["case_01"]["final_explanation"] == ANSWER["explanation"]
    assert reviews["case_12"]["decision"] == "edited"
    assert reviews["case_12"]["reason"] == "It names the wrong amount."
    assert reviews["case_12"]["final_explanation"] == "The dividend was $812.82."
    assert reviews["case_12"]["answer"] == ANSWER  # what Claude wrote is kept
    assert reviews["case_12"]["reviewer"] == "Olu"


def test_a_reason_is_needed_to_reject(data, monkeypatch):
    typed(monkeypatch, "x", "r", "", "The cause is not proven.", "q")
    assert review_all(data, "Olu") == 1
    review = load_reviews(data)["case_01"]
    assert (review["decision"], review["reason"]) == ("rejected", "The cause is not proven.")


def test_it_carries_on_where_you_stopped(data, monkeypatch):
    typed(monkeypatch, "a", "q")
    assert review_all(data, "Olu") == 1
    typed(monkeypatch, "a")
    assert review_all(data, "Olu") == 1
    assert set(load_reviews(data)) == {"case_01", "case_12"}


def test_an_earlier_decision_is_kept_as_a_record(data, monkeypatch):
    typed(monkeypatch, "a")
    review_all(data, "Olu", "case_12")
    typed(monkeypatch, "r", "I missed a mistake.")
    review_all(data, "Olu", "case_12")
    lines = (data / "results" / "reviews.jsonl").read_text().splitlines()
    assert [json.loads(line)["decision"] for line in lines] == ["accepted", "rejected"]
    assert load_reviews(data)["case_12"]["decision"] == "rejected"


def test_a_decision_does_not_carry_over_to_a_new_answer(data, monkeypatch):
    typed(monkeypatch, "a", "a")
    review_all(data, "Olu")
    path = data / "results" / "explanations.json"
    saved = json.loads(path.read_text())
    saved["case_12"]["answer"] = {**ANSWER, "explanation": "A different answer."}
    path.write_text(json.dumps(saved))
    assert set(load_reviews(data)) == {"case_01"}


def test_the_score_says_when_there_is_nothing_to_score(data, capsys):
    (data / "results" / "explanations.json").write_text("{}")
    print_explanations(data)
    printed = capsys.readouterr().out
    assert "Nothing to score" in printed
    assert "Wording to look at" not in printed
