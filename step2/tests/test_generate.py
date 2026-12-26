"""Tests for the record generator."""

import csv
from decimal import Decimal

import pytest

from prip.generate import FUNDS, OPENING_CASH, generate

SEEDS = range(1, 21)
FILES = ["positions.csv", "cash.csv", "entries.csv"]


def read(path):
    with path.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


@pytest.fixture(params=SEEDS)
def records(request, tmp_path):
    """Make a month of records for each of 20 seeds and read them back."""
    generate(request.param, tmp_path)
    return {
        side: {name: read(tmp_path / side / name) for name in FILES}
        for side in ["manager", "custodian"]
    }


def waiting(records, day):
    """Trades made on or before a day that settle after it."""
    entries = records["manager"]["entries.csv"]
    return [e for e in entries if e["trade_date"] <= day < e["settle_date"]]


def test_same_seed_gives_the_same_files(tmp_path):
    generate(7, tmp_path / "a")
    generate(7, tmp_path / "b")
    generate(8, tmp_path / "c")
    first, second, other = (
        (tmp_path / run / "manager" / "positions.csv").read_text() for run in "abc"
    )
    assert first == second
    assert first != other


def test_units_differ_only_by_trades_waiting_to_settle(records):
    manager = records["manager"]["positions.csv"]
    custodian = records["custodian"]["positions.csv"]
    assert len(manager) == len(custodian) == 21 * len(FUNDS)
    for ours, theirs in zip(manager, custodian, strict=True):
        assert (ours["date"], ours["fund"]) == (theirs["date"], theirs["fund"])
        unsettled = sum(
            int(e["units"]) for e in waiting(records, ours["date"]) if e["fund"] == ours["fund"]
        )
        assert int(ours["units"]) - int(theirs["units"]) == unsettled


def test_cash_differs_only_by_trades_waiting_to_settle(records):
    manager = records["manager"]["cash.csv"]
    custodian = records["custodian"]["cash.csv"]
    for ours, theirs in zip(manager, custodian, strict=True):
        unsettled = sum(Decimal(e["cash_usd"]) for e in waiting(records, ours["date"]))
        assert Decimal(ours["cash_usd"]) - Decimal(theirs["cash_usd"]) == unsettled


def test_prices_and_rates_agree(records):
    for ours, theirs in zip(
        records["manager"]["positions.csv"], records["custodian"]["positions.csv"], strict=True
    ):
        assert ours["price_usd"] == theirs["price_usd"]
        assert ours["usd_to_cad"] == theirs["usd_to_cad"]


def test_closing_cash_is_opening_cash_plus_all_entries(records):
    for side in ["manager", "custodian"]:
        total = sum(Decimal(e["cash_usd"]) for e in records[side]["entries.csv"])
        assert Decimal(records[side]["cash.csv"][-1]["cash_usd"]) == OPENING_CASH + total


def test_nothing_goes_below_zero(records):
    for side in ["manager", "custodian"]:
        assert all(int(p["units"]) > 0 for p in records[side]["positions.csv"])
        assert all(Decimal(c["cash_usd"]) > 0 for c in records[side]["cash.csv"])


def test_split_doubles_units_and_moves_no_cash(records):
    entries = records["manager"]["entries.csv"]
    split = next(e for e in entries if e["kind"] == "split")
    units = {
        p["date"]: int(p["units"])
        for p in records["manager"]["positions.csv"]
        if p["fund"] == split["fund"]
    }
    before = [n for day, n in units.items() if day < split["trade_date"]][-1]
    assert units[split["trade_date"]] == before * 2
    assert Decimal(split["cash_usd"]) == 0


def test_fee_is_charged_once(records):
    fees = [e for e in records["custodian"]["entries.csv"] if e["kind"] == "fee"]
    assert len(fees) == 1
    assert -120 <= Decimal(fees[0]["cash_usd"]) <= -60


def test_nothing_is_waiting_when_a_clean_month_ends(records):
    last_day = records["manager"]["cash.csv"][-1]["date"]
    assert waiting(records, last_day) == []
