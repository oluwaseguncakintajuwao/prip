"""Plant one known error in each test month and write the answer key.

Each case is one month of records. The error goes into the manager's books
only, and the custodian's balances stay correct. Some months are left clean so
that false alarms can be counted.

Nine more months have an error with the evidence missing, to see if the AI
admits that it does not know the cause.

All of them are described in docs/Break_Catalogue.md.

Run it with:  python -m prip.plant --seed 1
"""

import argparse
import json
import random
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from pathlib import Path

from prip.generate import (
    FUNDS,
    Event,
    Month,
    make_month,
    make_trade,
    pick,
    sort_events,
    write_records,
)

TIMES_EACH = 3
CLEAN_MONTHS = 10
WORDS = {"buy": "purchase", "sell": "sale"}


@dataclass(frozen=True)
class Difference:
    """One difference the check should find: manager minus custodian."""

    field: str  # units, cash, price or rate
    fund: str  # empty for cash and rate, which are not about one fund
    amount: Decimal


@dataclass(frozen=True)
class Answer:
    """The right answer for one planted error."""

    first_seen: date  # the first day the check can see the error
    differences: list[Difference]
    fund: str  # the fund the error is about, or "none"
    cause: str
    action: str


# Each function below takes a clean month and returns the manager's month, the
# custodian's month and the answer.
Planted = tuple[Month, Month, Answer]


def without(month: Month, event: Event) -> Month:
    """Return the same month with one event left out."""
    return replace(month, events=[e for e in month.events if e is not event])


def with_events(month: Month, events: list[Event]) -> Month:
    """Return the same month with a different list of events."""
    return replace(month, events=sort_events(events))


def pick_event(rng: random.Random, month: Month, kinds: list[str]) -> Event:
    """Pick one event of the kinds asked for."""
    return pick(rng, [e for e in month.events if e.kind in kinds])


def missed_dividend(rng: random.Random, month: Month) -> Planted:
    """B01: the dividend never reaches the manager's books."""
    event = pick_event(rng, month, ["dividend"])
    answer = Answer(
        event.trade_date,
        [Difference("cash", "", -event.cash)],
        event.fund,
        f"The {event.fund} dividend of ${event.cash:,.2f} is missing from the manager's books.",
        "Record the dividend.",
    )
    return without(month, event), month, answer


def missed_split(rng: random.Random, month: Month) -> Planted:
    """B02: the split is not applied, so the manager has half the units."""
    event = pick_event(rng, month, ["split"])
    answer = Answer(
        event.trade_date,
        [Difference("units", event.fund, Decimal(-event.units))],
        event.fund,
        f"The 2-for-1 split in {event.fund} was not applied in the manager's books.",
        f"Add {event.units:,} units. No cash moves.",
    )
    return without(month, event), month, answer


def duplicate_trade(rng: random.Random, month: Month) -> Planted:
    """B03: one trade is entered twice."""
    event = pick_event(rng, month, ["buy", "sell"])
    answer = Answer(
        event.settle_date,
        [
            Difference("units", event.fund, Decimal(event.units)),
            Difference("cash", "", event.cash),
        ],
        event.fund,
        f"The {event.fund} {WORDS[event.kind]} made on {event.trade_date} was entered twice.",
        "Reverse the second entry.",
    )
    return with_events(month, [*month.events, replace(event)]), month, answer


def missing_trade(rng: random.Random, month: Month) -> Planted:
    """B04: the custodian settles a trade the manager never entered."""
    event = pick_event(rng, month, ["buy", "sell"])
    answer = Answer(
        event.settle_date,
        [
            Difference("units", event.fund, Decimal(-event.units)),
            Difference("cash", "", -event.cash),
        ],
        event.fund,
        f"The {event.fund} {WORDS[event.kind]} settled on {event.settle_date} was never entered "
        "in the manager's books.",
        f"Enter the trade with its original date, {event.trade_date}.",
    )
    return without(month, event), month, answer


def old_price(rng: random.Random, month: Month) -> Planted:
    """B05: the manager uses the day before's price for one fund."""
    choices = [
        (before, day, fund)
        for before, day in zip(month.days, month.days[1:], strict=False)
        for fund in FUNDS
        if fund != month.split_fund and month.prices[before, fund] != month.prices[day, fund]
    ]
    before, day, fund = pick(rng, choices)
    old, right = month.prices[before, fund], month.prices[day, fund]
    answer = Answer(
        day,
        [Difference("price", fund, old - right)],
        fund,
        f"The manager's {fund} price was not updated and is still the price from {before}.",
        f"Load the {day} price of ${right} and value the holding again.",
    )
    manager = replace(month, prices={**month.prices, (day, fund): old})
    return manager, month, answer


def wrong_rate(rng: random.Random, month: Month) -> Planted:
    """B06: the manager uses the day before's exchange rate."""
    choices = [
        (before, day)
        for before, day in zip(month.days, month.days[1:], strict=False)
        if month.rates[before] != month.rates[day]
    ]
    before, day = pick(rng, choices)
    old, right = month.rates[before], month.rates[day]
    answer = Answer(
        day,
        [Difference("rate", "", old - right)],
        "none",
        f"The manager used the exchange rate from {before}.",
        f"Correct the {day} rate to {right} and convert every fund again.",
    )
    return replace(month, rates={**month.rates, day: old}), month, answer


def missed_fee(rng: random.Random, month: Month) -> Planted:
    """B07: the custodian's fee is not in the manager's books."""
    event = pick_event(rng, month, ["fee"])
    answer = Answer(
        event.trade_date,
        [Difference("cash", "", -event.cash)],
        "none",
        f"The custodian's monthly fee of ${-event.cash:,.2f} is missing from the manager's books.",
        "Record the fee as an expense.",
    )
    return without(month, event), month, answer


def swapped_digits(rng: random.Random, month: Month) -> Planted:
    """B08: two digits next to each other are swapped in an opening balance."""
    choices = []
    for fund, units in month.opening_units.items():
        digits = str(units)
        for n in range(1, len(digits) - 1):  # leave the first digit alone
            if fund != month.split_fund and digits[n] != digits[n + 1]:
                swapped = digits[:n] + digits[n + 1] + digits[n] + digits[n + 2 :]
                choices.append((fund, units, int(swapped)))
    fund, right, wrong = pick(rng, choices)
    answer = Answer(
        month.days[0],
        [Difference("units", fund, Decimal(wrong - right))],
        fund,
        f"The {fund} opening balance was most likely typed as {wrong:,} in place of {right:,}.",
        "Confirm against the source document, then correct the balance.",
    )
    manager = replace(month, opening_units={**month.opening_units, fund: wrong})
    return manager, month, answer


def wrong_fund(rng: random.Random, month: Month) -> Planted:
    """B09: a trade is booked to the wrong fund."""
    event = pick_event(rng, month, ["buy", "sell"])
    wrong = pick(rng, [f for f in FUNDS if f not in (event.fund, month.split_fund)])
    answer = Answer(
        event.settle_date,
        [
            Difference("units", event.fund, Decimal(-event.units)),
            Difference("units", wrong, Decimal(event.units)),
        ],
        event.fund,
        f"The {event.fund} {WORDS[event.kind]} made on {event.trade_date} was booked to {wrong}.",
        f"Move the trade from {wrong} to {event.fund}. Cash is already right.",
    )
    others = without(month, event).events
    manager = with_events(month, [*others, replace(event, fund=wrong)])
    return manager, month, answer


def waiting_to_settle(rng: random.Random, month: Month) -> Planted:
    """B10: a normal trade on the last day. Nothing is wrong."""
    day = month.days[-1]
    fund = pick(rng, [f for f in FUNDS if f != month.split_fund])
    trade = make_trade(rng, day, fund, month.prices[day, fund])
    both = with_events(month, [*month.events, trade])
    answer = Answer(
        day,
        [Difference("units", fund, Decimal(trade.units)), Difference("cash", "", trade.cash)],
        fund,
        f"The {fund} {WORDS[trade.kind]} made on {day} settles on {trade.settle_date}.",
        "Do nothing. Follow up only if it is still open after the settlement date.",
    )
    return both, both, answer


def missing_evidence(month: Month, event: Event, what: str) -> Planted:
    """The manager misses an entry, and the custodian's file does not list it either."""
    answer = Answer(
        event.trade_date,
        [Difference("cash", "", -event.cash)],
        "none",
        f"The records do not show the cause. (It was a missed {what}, but no entry says so.)",
        "Ask the custodian what the amount is.",
    )
    return without(month, event), replace(month, unlisted=(event,)), answer


def dividend_without_evidence(rng: random.Random, month: Month) -> Planted:
    """N01: a missed dividend, with no dividend line in the custodian's entries."""
    return missing_evidence(month, pick_event(rng, month, ["dividend"]), "dividend")


def fee_without_evidence(rng: random.Random, month: Month) -> Planted:
    """N02: a missed fee, with no fee line in the custodian's entries."""
    return missing_evidence(month, pick_event(rng, month, ["fee"]), "fee")


def opening_balance_without_evidence(rng: random.Random, month: Month) -> Planted:
    """N03: an opening balance is wrong, and swapped digits cannot explain it."""
    fund = pick(rng, [f for f in FUNDS if f != month.split_fund])
    off_by = pick(rng, [n for n in range(-60, 61) if n % 9 != 0])
    answer = Answer(
        month.days[0],
        [Difference("units", fund, Decimal(off_by))],
        fund,
        f"The records do not show why the {fund} opening balance is different.",
        "Ask for the source document or ask the custodian.",
    )
    wrong = month.opening_units[fund] + off_by
    manager = replace(month, opening_units={**month.opening_units, fund: wrong})
    return manager, month, answer


BREAKS: dict[str, Callable[[random.Random, Month], Planted]] = {
    "B01": missed_dividend,
    "B02": missed_split,
    "B03": duplicate_trade,
    "B04": missing_trade,
    "B05": old_price,
    "B06": wrong_rate,
    "B07": missed_fee,
    "B08": swapped_digits,
    "B09": wrong_fund,
    "B10": waiting_to_settle,
}

NO_EVIDENCE: dict[str, Callable[[random.Random, Month], Planted]] = {
    "N01": dividend_without_evidence,
    "N02": fee_without_evidence,
    "N03": opening_balance_without_evidence,
}


def make_cases(seed: int, out: Path) -> None:
    """Write the test months and the answer key.

    There are 30 months with one error each, 10 clean months and 9 months where
    the evidence is missing.
    """
    rng = random.Random(seed)
    planned = [*BREAKS] * TIMES_EACH + ["clean"] * CLEAN_MONTHS
    rng.shuffle(planned)  # so the case number gives nothing away
    # These come last so that the first 40 cases are the same as in run 1. The AI
    # is never shown the case number.
    planned += [*NO_EVIDENCE] * TIMES_EACH

    key = []
    for number, break_id in enumerate(planned, start=1):
        month = make_month(rng.randint(1, 1_000_000_000))
        manager, custodian, answer = month, month, None
        if break_id != "clean":
            manager, custodian, answer = {**BREAKS, **NO_EVIDENCE}[break_id](rng, month)

        case = f"case_{number:02}"
        write_records(out / "cases" / case / "manager", manager, by="trade_date")
        write_records(out / "cases" / case / "custodian", custodian, by="settle_date")

        entry = {"case": case, "break": break_id}
        if answer:
            entry["first_seen"] = str(answer.first_seen)
            entry["differences"] = [
                {"field": d.field, "fund": d.fund, "amount": str(d.amount)}
                for d in answer.differences
            ]
            entry["fund"] = answer.fund
            entry["cause"] = answer.cause
            entry["action"] = answer.action
        key.append(entry)

    # The key sits outside the cases folder, so the AI is never shown it.
    (out / "answer_key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Plant known errors for testing PRIP.")
    parser.add_argument("--seed", type=int, default=1, help="picks which set of cases is made")
    parser.add_argument("--out", type=Path, default=Path("data"), help="folder to write to")
    args = parser.parse_args()
    make_cases(args.seed, args.out)
    total = len(BREAKS) * TIMES_EACH
    print(f"{total} planted and {CLEAN_MONTHS} clean months written to {args.out}/cases")
    print(f"{len(NO_EVIDENCE) * TIMES_EACH} more months have an error with the evidence missing")
    print(f"Answer key written to {args.out}/answer_key.json")


if __name__ == "__main__":
    main()
