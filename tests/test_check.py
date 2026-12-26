"""Tests for the SQL check and the score."""

from datetime import date
from decimal import Decimal

import pytest

from prip.check import run_check, save
from prip.plant import make_cases
from prip.score import score


@pytest.fixture(scope="module", params=[1, 2, 3])
def data(request, tmp_path_factory):
    """Make 40 cases, then run the check while the answer key is out of reach."""
    folder = tmp_path_factory.mktemp("data")
    make_cases(request.param, folder)
    key = folder / "answer_key.json"
    hidden = key.rename(folder / "hidden.json")
    save(run_check(folder / "cases"), folder / "results")
    hidden.rename(key)
    return folder


def test_every_case_is_right(data):
    marks = score(data)
    assert len(marks) == 40
    assert [m for m in marks if not m["right"]] == []


def test_score_notices_a_missed_break(data, tmp_path):
    """Take one line out of the results. The score should no longer be perfect."""
    (tmp_path / "results").mkdir()
    for name in ["answer_key.json", "results/breaks.csv", "results/waiting.csv"]:
        (tmp_path / name).write_text((data / name).read_text())
    breaks = tmp_path / "results" / "breaks.csv"
    breaks.write_text("\n".join(breaks.read_text().splitlines()[:-1]) + "\n")
    assert sum(not m["right"] for m in score(tmp_path)) == 1


def test_case_12_matches_the_answer_worked_out_by_hand(tmp_path):
    """Two days I worked out by hand before the check was written.

    On 12 November a dividend is missing and a purchase is waiting to settle.
    On 13 November the purchase has settled, a new sale is waiting, and the
    dividend is still missing.
    """
    make_cases(1, tmp_path)
    rows = (
        run_check(tmp_path / "cases")
        .execute(
            """SELECT date, difference, waiting, break_amount FROM daily
            WHERE case_id = 'case_12' AND field = 'cash'
            AND date IN ('2026-11-12', '2026-11-13') ORDER BY date"""
        )
        .fetchall()
    )
    assert rows == [
        (date(2026, 11, 12), Decimal("-1878.42"), Decimal("-1065.60"), Decimal("-812.82")),
        (date(2026, 11, 13), Decimal("2399.10"), Decimal("3211.92"), Decimal("-812.82")),
    ]


def spoil(path, change):
    """Change the lines of a file."""
    path.write_text("\n".join(change(path.read_text().splitlines())) + "\n")


@pytest.mark.parametrize(
    ("file", "change", "message"),
    [
        ("positions.csv", lambda lines: lines[:-1], "positions that only one side has"),
        ("cash.csv", lambda lines: lines[:-1], "cash balances that only one side has"),
        ("positions.csv", lambda lines: [*lines, lines[-1]], "positions listed more than once"),
        ("cash.csv", lambda lines: [*lines[:-1], "2026-11-30,"], "empty values"),
    ],
)
def test_incomplete_records_stop_the_run(tmp_path, file, change, message):
    make_cases(1, tmp_path)
    spoil(tmp_path / "cases" / "case_05" / "custodian" / file, change)
    with pytest.raises(ValueError, match=message):
        run_check(tmp_path / "cases")
