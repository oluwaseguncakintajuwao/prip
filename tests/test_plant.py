"""Tests for the planted errors and the answer key.

The tests compare the two sets of files themselves, without using any code from
plant.py, and check that the answer key matches what they find.
"""

import csv
import json
from collections import Counter
from decimal import Decimal

import pytest

from prip.plant import BREAKS, CLEAN_MONTHS, NO_EVIDENCE, TIMES_EACH, make_cases


def read(path):
    with path.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


@pytest.fixture(scope="module", params=[1, 2, 3, 4, 5])
def made(request, tmp_path_factory):
    out = tmp_path_factory.mktemp("made")
    make_cases(request.param, out)
    return out, json.loads((out / "answer_key.json").read_text())


def find_differences(folder, allow_waiting=True):
    """List every difference by day, leaving out trades waiting to settle."""
    ours = {name: read(folder / "manager" / f"{name}.csv") for name in ["positions", "cash"]}
    theirs = {name: read(folder / "custodian" / f"{name}.csv") for name in ["positions", "cash"]}
    entries = read(folder / "manager" / "entries.csv")

    found = {}
    for a, b in zip(ours["cash"], theirs["cash"], strict=True):
        day = a["date"]
        waiting = [e for e in entries if e["trade_date"] <= day < e["settle_date"]]
        if not allow_waiting:
            waiting = []
        today = {}
        cash = Decimal(a["cash_usd"]) - Decimal(b["cash_usd"])
        today["cash", ""] = cash - sum(Decimal(e["cash_usd"]) for e in waiting)
        for p, q in zip(ours["positions"], theirs["positions"], strict=True):
            if p["date"] != day:
                continue
            fund = p["fund"]
            units = Decimal(p["units"]) - Decimal(q["units"])
            today["units", fund] = units - sum(
                Decimal(e["units"]) for e in waiting if e["fund"] == fund
            )
            today["price", fund] = Decimal(p["price_usd"]) - Decimal(q["price_usd"])
            today["rate", ""] = Decimal(p["usd_to_cad"]) - Decimal(q["usd_to_cad"])
        found[day] = {key: amount for key, amount in today.items() if amount != 0}
    return found


def expected(entry):
    return {(d["field"], d["fund"]): Decimal(d["amount"]) for d in entry["differences"]}


def test_each_error_is_planted_three_times(made):
    _, key = made
    counts = Counter(entry["break"] for entry in key)
    assert counts == {**dict.fromkeys([*BREAKS, *NO_EVIDENCE], TIMES_EACH), "clean": CLEAN_MONTHS}


def test_clean_months_have_no_differences(made):
    out, key = made
    for entry in key:
        if entry["break"] == "clean":
            found = find_differences(out / "cases" / entry["case"])
            assert not any(found.values()), entry["case"]


def test_answer_key_matches_the_records(made):
    out, key = made
    for entry in key:
        if entry["break"] in ("clean", "B10"):
            continue
        found = find_differences(out / "cases" / entry["case"])
        days_with_differences = [day for day, today in found.items() if today]
        assert days_with_differences[0] == entry["first_seen"], entry
        assert found[entry["first_seen"]] == expected(entry), entry


def test_errors_stay_open_until_someone_fixes_them(made):
    """A price or rate is only wrong for one day. Everything else carries on."""
    out, key = made
    for entry in key:
        if entry["break"] in ("clean", "B10"):
            continue
        found = find_differences(out / "cases" / entry["case"])
        later = [today for day, today in found.items() if day > entry["first_seen"]]
        one_day_only = entry["break"] in ("B05", "B06")
        assert all(today == ({} if one_day_only else expected(entry)) for today in later), entry


def test_b10_is_only_a_trade_waiting_to_settle(made):
    out, key = made
    for entry in key:
        if entry["break"] == "B10":
            folder = out / "cases" / entry["case"]
            assert not any(find_differences(folder).values())
            last = find_differences(folder, allow_waiting=False)[entry["first_seen"]]
            assert last == expected(entry)


def test_swapped_digits_divide_by_nine(made):
    _, key = made
    for entry in key:
        if entry["break"] == "B08":
            assert Decimal(entry["differences"][0]["amount"]) % 9 == 0


def test_missing_evidence_is_really_missing(made):
    """The amount must not be in either side's entries or be explained by swapped digits."""
    out, key = made
    for entry in key:
        amount = Decimal(entry["differences"][0]["amount"]) if "differences" in entry else None
        if entry["break"] in ("N01", "N02"):
            for side in ("manager", "custodian"):
                rows = read(out / "cases" / entry["case"] / side / "entries.csv")
                assert all(abs(Decimal(r["cash_usd"])) != abs(amount) for r in rows), entry
                assert [int(r["entry"]) for r in rows] == list(range(1, len(rows) + 1))
        if entry["break"] == "N03":
            assert amount % 9 != 0


def test_the_cases_do_not_give_the_answer_away(made):
    out, _ = made
    names = {path.name for path in (out / "cases").rglob("*") if path.is_file()}
    assert names == {"positions.csv", "cash.csv", "entries.csv"}


def test_same_seed_gives_the_same_cases(tmp_path):
    make_cases(7, tmp_path / "a")
    make_cases(7, tmp_path / "b")
    for path in (tmp_path / "a").rglob("*.*"):
        assert path.read_text() == (tmp_path / "b" / path.relative_to(tmp_path / "a")).read_text()
