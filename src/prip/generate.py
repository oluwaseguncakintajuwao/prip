"""Create one month of made-up records for Olu, the asset manager.

Two sets of records are written: the manager's books and the custodian's
records. They start from the same list of events, so they agree with each
other except for trades that are still waiting to settle.

No errors are planted here. That is the next step.

Run it with:  python -m prip.generate --seed 1
"""

import argparse
import csv
import random
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FIRST_DAY = date(2026, 11, 2)
LAST_DAY = date(2026, 11, 30)
OPENING_CASH = Decimal("500000.00")
OPENING_RATE = Decimal("1.3700")  # Canadian dollars for one US dollar
MONTHLY_FEE = Decimal("85.00")
NUMBER_OF_TRADES = 12

# Fund code: (type of fund, opening units, opening price in US dollars)
FUNDS = {
    "F01": ("US large companies", 1000, "480.00"),
    "F02": ("US growth companies", 600, "500.00"),
    "F03": ("US small companies", 1200, "210.00"),
    "F04": ("Developed markets outside North America", 2000, "82.00"),
    "F05": ("Emerging markets", 2400, "45.00"),
    "F06": ("Broad US bonds", 2000, "99.00"),
    "F07": ("Long-term US government bonds", 1200, "92.50"),
    "F08": ("US corporate bonds", 1400, "108.00"),
    "F09": ("US real estate", 1600, "88.00"),
    "F10": ("Gold", 800, "240.00"),
}
SPLIT_FUND = "F02"  # has a 2-for-1 split part way through the month
DIVIDENDS = {"F06": "0.32", "F07": "0.30", "F08": "0.41"}  # US dollars per unit


@dataclass(frozen=True)
class Event:
    """One thing that changes the portfolio: a trade, dividend, split or fee.

    Units and cash are the change to the portfolio, so a sale has negative
    units and positive cash.
    """

    kind: str
    trade_date: date
    settle_date: date
    fund: str
    units: int
    cash: Decimal


def round_to(amount: Decimal, places: str) -> Decimal:
    """Round the way a bank does, with halves going up."""
    return amount.quantize(Decimal(places), rounding=ROUND_HALF_UP)


def business_days(first: date, last: date) -> list[date]:
    """List every Monday to Friday between two dates. Holidays are ignored."""
    all_days = [first + timedelta(days=n) for n in range((last - first).days + 1)]
    return [day for day in all_days if day.weekday() < 5]


def next_business_day(day: date) -> date:
    """Return the next Monday to Friday after a date."""
    day += timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def make_prices(rng: random.Random, days: list[date], split_day: date) -> dict:
    """Move each fund's price up or down by at most 1% a day."""
    prices = {}
    for fund, (_, _, opening_price) in FUNDS.items():
        price = Decimal(opening_price)
        for day in days:
            if fund == SPLIT_FUND and day == split_day:
                price = price / 2
            change = Decimal(rng.randint(-100, 100)) / 10000
            price = round_to(price * (1 + change), "0.01")
            prices[day, fund] = price
    return prices


def make_rates(rng: random.Random, days: list[date]) -> dict:
    """Move the exchange rate by at most 0.0050 a day."""
    rates = {}
    rate = OPENING_RATE
    for day in days:
        rate += Decimal(rng.randint(-50, 50)) / 10000
        rates[day] = rate
    return rates


def units_on(events: list[Event], fund: str, day: date, by: str) -> int:
    """Count the units of a fund at the end of a day.

    'by' is "trade_date" for the manager and "settle_date" for the custodian.
    """
    changes = [e.units for e in events if e.fund == fund and getattr(e, by) <= day]
    return FUNDS[fund][1] + sum(changes)


def cash_on(events: list[Event], day: date, by: str) -> Decimal:
    """Work out the cash balance at the end of a day."""
    return OPENING_CASH + sum(e.cash for e in events if getattr(e, by) <= day)


def make_events(rng: random.Random, days: list[date], prices: dict, split_day: date) -> list[Event]:
    """Create the month's trades, split, dividends and fee."""
    events = []

    # Trades. Each one is 1% to 5% of the opening units. The split fund is left
    # out so that no trade is waiting to settle on the day of the split.
    tradable = [fund for fund in FUNDS if fund != SPLIT_FUND]
    for _ in range(NUMBER_OF_TRADES):
        day = days[rng.randint(0, len(days) - 1)]
        fund = tradable[rng.randint(0, len(tradable) - 1)]
        units = FUNDS[fund][1] * rng.randint(1, 5) // 100
        if rng.randint(0, 1) == 0:
            units = -units  # a sale
        kind = "buy" if units > 0 else "sell"
        cash = -units * prices[day, fund]
        events.append(Event(kind, day, next_business_day(day), fund, units, cash))

    # A 2-for-1 split doubles the units and moves no cash.
    held = units_on(events, SPLIT_FUND, split_day, "settle_date")
    zero = Decimal("0.00")
    events.append(Event("split", split_day, split_day, SPLIT_FUND, held, zero))

    # Dividends are paid mid-month on the units the custodian holds that day.
    pay_day = days[len(days) // 2]
    for fund, per_unit in DIVIDENDS.items():
        held = units_on(events, fund, pay_day, "settle_date")
        cash = round_to(held * Decimal(per_unit), "0.01")
        events.append(Event("dividend", pay_day, pay_day, fund, 0, cash))

    # The custodian takes its fee on the last day.
    events.append(Event("fee", days[-1], days[-1], "", 0, -MONTHLY_FEE))

    return sorted(events, key=lambda e: (e.trade_date, e.kind, e.fund))


def write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    """Write one CSV file."""
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def write_records(
    folder: Path, events: list[Event], days: list[date], prices: dict, rates: dict, by: str
) -> None:
    """Write one side's records: positions, cash balances and entries."""
    folder.mkdir(parents=True, exist_ok=True)

    positions = []
    for day in days:
        for fund in FUNDS:
            units = units_on(events, fund, day, by)
            value_usd = units * prices[day, fund]
            value_cad = round_to(value_usd * rates[day], "0.01")
            positions.append(
                [day, fund, units, prices[day, fund], value_usd, rates[day], value_cad]
            )
    header = ["date", "fund", "units", "price_usd", "value_usd", "usd_to_cad", "value_cad"]
    write_csv(folder / "positions.csv", header, positions)

    balances = [[day, cash_on(events, day, by)] for day in days]
    write_csv(folder / "cash.csv", ["date", "cash_usd"], balances)

    # Each side only lists what it has recorded by the last day.
    recorded = [e for e in events if getattr(e, by) <= days[-1]]
    entries = [
        [number, e.kind, e.trade_date, e.settle_date, e.fund, e.units, e.cash]
        for number, e in enumerate(recorded, start=1)
    ]
    header = ["entry", "kind", "trade_date", "settle_date", "fund", "units", "cash_usd"]
    write_csv(folder / "entries.csv", header, entries)


def generate(seed: int, out: Path) -> None:
    """Create both sets of records. The same seed always gives the same files."""
    rng = random.Random(seed)
    days = business_days(FIRST_DAY, LAST_DAY)
    split_day = days[len(days) // 3]
    prices = make_prices(rng, days, split_day)
    rates = make_rates(rng, days)
    events = make_events(rng, days, prices, split_day)
    write_records(out / "manager", events, days, prices, rates, by="trade_date")
    write_records(out / "custodian", events, days, prices, rates, by="settle_date")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create made-up records for PRIP.")
    parser.add_argument("--seed", type=int, default=1, help="picks which month is made")
    parser.add_argument("--out", type=Path, default=Path("data"), help="folder to write to")
    args = parser.parse_args()
    generate(args.seed, args.out)
    print(f"Records written to {args.out}/manager and {args.out}/custodian")


if __name__ == "__main__":
    main()
