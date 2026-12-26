"""Create one month of made-up records for Olu, the asset manager.

Two sets of records are written: the manager's books and the custodian's
records. They start from the same list of events, so they agree with each
other except for trades that are still waiting to settle.

No errors are planted here. That happens in plant.py.

Run it with:  python -m prip.generate --seed 1
"""

import argparse
import csv
import random
from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FIRST_DAY = date(2026, 11, 2)
LAST_DAY = date(2026, 11, 30)
OPENING_CASH = Decimal("500000.00")
OPENING_RATE = Decimal("1.3700")  # Canadian dollars for one US dollar
NUMBER_OF_TRADES = 12

# Fund code: (type of fund, opening units, opening price in US dollars)
FUNDS = {
    "F01": ("US large companies", 1030, "480.00"),
    "F02": ("US growth companies", 620, "500.00"),
    "F03": ("US small companies", 1240, "210.00"),
    "F04": ("Developed markets outside North America", 2130, "82.00"),
    "F05": ("Emerging markets", 2410, "45.00"),
    "F06": ("Broad US bonds", 2080, "99.00"),
    "F07": ("Long-term US government bonds", 1350, "92.50"),
    "F08": ("US corporate bonds", 1470, "108.00"),
    "F09": ("US real estate", 1650, "88.00"),
    "F10": ("Gold", 840, "240.00"),
}
SPLIT_FUNDS = ["F01", "F02", "F03", "F04", "F05"]  # one of these splits each month
DIVIDEND_FUNDS = ["F06", "F07", "F08"]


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


@dataclass(frozen=True)
class Month:
    """Everything needed to write one side's records for a month."""

    days: list[date]
    opening_units: dict[str, int]
    prices: dict[tuple[date, str], Decimal]
    rates: dict[date, Decimal]
    events: list[Event]
    split_fund: str
    unlisted: tuple[Event, ...] = ()  # events that change the balances but are not in the entries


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


def make_prices(rng: random.Random, days: list[date], split_fund: str, split_day: date) -> dict:
    """Move each fund's price up or down by at most 1% a day."""
    prices = {}
    for fund, (_, _, opening_price) in FUNDS.items():
        price = Decimal(opening_price)
        for day in days:
            if fund == split_fund and day == split_day:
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


def units_on(month: Month, fund: str, day: date, by: str) -> int:
    """Count the units of a fund at the end of a day.

    'by' is "trade_date" for the manager and "settle_date" for the custodian.
    """
    changes = [e.units for e in month.events if e.fund == fund and getattr(e, by) <= day]
    return month.opening_units[fund] + sum(changes)


def cash_on(month: Month, day: date, by: str) -> Decimal:
    """Work out the cash balance at the end of a day."""
    return OPENING_CASH + sum(e.cash for e in month.events if getattr(e, by) <= day)


def make_trade(rng: random.Random, day: date, fund: str, price: Decimal) -> Event:
    """Create one trade of 1% to 5% of the fund's opening units."""
    units = FUNDS[fund][1] * rng.randint(1, 5) // 100
    kind = "buy"
    if rng.randint(0, 1) == 0:
        kind, units = "sell", -units
    return Event(kind, day, next_business_day(day), fund, units, -units * price)


def pick(rng: random.Random, items: list):
    """Pick one item from a list."""
    return items[rng.randint(0, len(items) - 1)]


def sort_events(events: list[Event]) -> list[Event]:
    """Put events in the order they were made."""
    return sorted(events, key=lambda e: (e.trade_date, e.kind, e.fund))


def make_month(seed: int) -> Month:
    """Create one clean month. The same seed always gives the same month."""
    rng = random.Random(seed)
    days = business_days(FIRST_DAY, LAST_DAY)
    split_fund = pick(rng, SPLIT_FUNDS)
    split_day = pick(rng, days[3:-3])
    pay_day = pick(rng, days[3:-3])
    prices = make_prices(rng, days, split_fund, split_day)
    rates = make_rates(rng, days)
    opening_units = {fund: units for fund, (_, units, _) in FUNDS.items()}
    events: list[Event] = []
    month = Month(days, opening_units, prices, rates, events, split_fund)

    # Trades. None are made on the last day, so nothing is waiting to settle
    # when a clean month ends. The split fund is not traded, which keeps the
    # split simple.
    tradable = [fund for fund in FUNDS if fund != split_fund]
    for _ in range(NUMBER_OF_TRADES):
        day = pick(rng, days[:-1])
        fund = pick(rng, tradable)
        events.append(make_trade(rng, day, fund, prices[day, fund]))

    # A 2-for-1 split doubles the units and moves no cash.
    held = units_on(month, split_fund, split_day, "settle_date")
    events.append(Event("split", split_day, split_day, split_fund, held, Decimal("0.00")))

    # Dividends are paid on the units the custodian holds that day.
    for fund in DIVIDEND_FUNDS:
        per_unit = Decimal(rng.randint(20, 60)) / 100
        held = units_on(month, fund, pay_day, "settle_date")
        events.append(
            Event("dividend", pay_day, pay_day, fund, 0, round_to(held * per_unit, "0.01"))
        )

    # The custodian takes its fee on the last day.
    fee = round_to(Decimal(rng.randint(6000, 12000)) / 100, "0.01")
    events.append(Event("fee", days[-1], days[-1], "", 0, -fee))

    return replace(month, events=sort_events(events))


def write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    """Write one CSV file."""
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def write_records(folder: Path, month: Month, by: str) -> None:
    """Write one side's records: positions, cash balances and entries."""
    folder.mkdir(parents=True, exist_ok=True)

    positions = []
    for day in month.days:
        rate = month.rates[day]
        for fund in FUNDS:
            units = units_on(month, fund, day, by)
            price = month.prices[day, fund]
            value_usd = units * price
            value_cad = round_to(value_usd * rate, "0.01")
            positions.append([day, fund, units, price, value_usd, rate, value_cad])
    header = ["date", "fund", "units", "price_usd", "value_usd", "usd_to_cad", "value_cad"]
    write_csv(folder / "positions.csv", header, positions)

    balances = [[day, cash_on(month, day, by)] for day in month.days]
    write_csv(folder / "cash.csv", ["date", "cash_usd"], balances)

    # Each side only lists what it has recorded by the last day.
    recorded = [
        e for e in month.events if getattr(e, by) <= month.days[-1] and e not in month.unlisted
    ]
    entries = [
        [number, e.kind, e.trade_date, e.settle_date, e.fund, e.units, e.cash]
        for number, e in enumerate(recorded, start=1)
    ]
    header = ["entry", "kind", "trade_date", "settle_date", "fund", "units", "cash_usd"]
    write_csv(folder / "entries.csv", header, entries)


def generate(seed: int, out: Path) -> None:
    """Write both sets of records for one clean month."""
    month = make_month(seed)
    write_records(out / "manager", month, by="trade_date")
    write_records(out / "custodian", month, by="settle_date")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create made-up records for PRIP.")
    parser.add_argument("--seed", type=int, default=1, help="picks which month is made")
    parser.add_argument("--out", type=Path, default=Path("data"), help="folder to write to")
    args = parser.parse_args()
    generate(args.seed, args.out)
    print(f"Records written to {args.out}/manager and {args.out}/custodian")


if __name__ == "__main__":
    main()
