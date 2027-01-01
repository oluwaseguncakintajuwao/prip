"""Ask Claude to explain each difference the SQL check found.

Claude gets the records a person would look at: the difference, the balances
and both sides' entries up to that day. It never gets the answer key, and it
cannot change any records.

See what Claude would be sent (free):  python -m prip.explain --case case_12 --show
Ask about one case:                    python -m prip.explain --case case_12
Ask about every case:                  python -m prip.explain
"""

import argparse
import csv
import json
import os
import sys
from decimal import Decimal
from pathlib import Path
from typing import Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 8000  # the longest answer we will pay for, thinking included

# US dollars for one million tokens. A token is about three quarters of a word.
PRICE_IN = Decimal("0.10")
PRICE_OUT = Decimal("0.50")

RULES = """\
You help an investment operations team explain differences between an asset
manager's books and the custodian's records.

How the records work:
- A difference is always manager minus custodian.
- The manager records a trade on its trade date. The custodian records it on its
  settlement date, one business day later. Until then the trade is waiting to
  settle, which is normal.
- The custodian's records are treated as correct. Any error is in the manager's
  books.
- "break" is the part of a difference that trades waiting to settle do not
  explain. Explain only the rows where break is not 0. If break is 0 in every
  row, the cause is waiting_to_settle.
- Units are negative for a sale. For a split, units are the units added.
- Entry IDs starting with M are the manager's. IDs starting with C are the
  custodian's. The two sides number their entries separately.

Causes to choose from:
- missed_dividend: the manager did not record a dividend
- missed_split: the manager did not record a split
- duplicate_trade: the manager entered one trade twice
- missing_trade: the manager did not enter a trade
- old_price: the manager used an earlier day's price
- wrong_rate: the manager used the wrong exchange rate
- missed_fee: the manager did not record a fee
- swapped_digits: the manager's opening balance was typed with two digits swapped
- wrong_fund: the manager booked a trade to the wrong fund
- waiting_to_settle: nothing is wrong and the trade has not settled yet
- not_enough_evidence: the records do not show the cause

Your answer:
- fund: the fund the cause is about. For wrong_fund, give the fund the trade
  should have been booked to. Use none for a fee or an exchange rate.
- entries: the IDs of the entries that support your answer. Leave it empty if no
  entry does. Never give an ID that is not in the records.
- explanation: two or three plain sentences for a colleague. Start with the cause.
  Use only facts from the records. Do not mention trades waiting to settle unless
  they are the cause. If the evidence points to a cause without proving it, say
  "most likely".
- In the explanation, write the cause in everyday words, for example "missed
  dividend" and never "missed_dividend".
- Do not work out new numbers. Use only numbers that are in the records.
- Choose a cause only if something in the records shows it. An amount or a date
  that looks typical is not enough. If the records do not show the cause, choose
  not_enough_evidence and say what is missing. That is better than a guess.
"""


class Answer(BaseModel):
    """The form Claude has to fill in."""

    explanation: str
    cause: Literal[
        "missed_dividend",
        "missed_split",
        "duplicate_trade",
        "missing_trade",
        "old_price",
        "wrong_rate",
        "missed_fee",
        "swapped_digits",
        "wrong_fund",
        "waiting_to_settle",
        "not_enough_evidence",
    ]
    fund: Literal["F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F09", "F10", "none"]
    entries: list[str]
    action: Literal[
        "record_missing_entry",
        "reverse_extra_entry",
        "move_trade_to_right_fund",
        "correct_price",
        "correct_exchange_rate",
        "confirm_and_correct_opening_balance",
        "do_nothing",
        "ask_custodian",
    ]


def read(path: Path) -> list[dict]:
    """Read a CSV file into a list of rows."""
    with path.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def plain(number: str) -> str:
    """Write a number without extra zeros, so 812.8200 becomes 812.82."""
    return f"{Decimal(number).normalize():f}"


def find_questions(data: Path) -> dict[str, str]:
    """Return the cases that need explaining and the day to look at for each one.

    A case with a break is looked at on the day the break was first seen. A case
    without one is looked at only if something is still different at month end.
    """
    days = {}
    for row in read(data / "results" / "breaks.csv"):
        case, first_seen = row["case_id"], row["first_seen"]
        days[case] = min(first_seen, days.get(case, first_seen))
    for row in read(data / "results" / "daily.csv"):
        case = row["case_id"]
        if case not in days:
            month_end = read(data / "cases" / case / "manager" / "cash.csv")[-1]["date"]
            if row["date"] == month_end:
                days[case] = month_end
    return dict(sorted(days.items()))


def write_question(data: Path, case: str, day: str) -> str:
    """Put the evidence for one case into plain text. Nothing after `day` is included."""
    folder = data / "cases" / case
    lines = [f"Date: {day}", "", "DIFFERENCES", "field,fund,manager,custodian,difference,break"]
    for row in read(data / "results" / "daily.csv"):
        if row["case_id"] == case and row["date"] == day:
            numbers = [row[c] for c in ("manager", "custodian", "difference", "break_amount")]
            lines.append(",".join([row["field"], row["fund"], *map(plain, numbers)]))

    all_days = [row["date"] for row in read(folder / "manager" / "cash.csv")]
    shown = [d for d in all_days if d <= day][-2:]  # the day before and the day itself
    if day == all_days[0]:
        lines += ["", "This is the first day, so these are the opening balances."]

    for side, letter, date_used in [
        ("manager", "M", "trade_date"),
        ("custodian", "C", "settle_date"),
    ]:
        lines += ["", f"{side.upper()} CASH", "date,cash_usd"]
        for row in read(folder / side / "cash.csv"):
            if row["date"] in shown:
                lines.append(",".join(row.values()))
        lines += ["", f"{side.upper()} BALANCES", "date,fund,units,price_usd,usd_to_cad"]
        for row in read(folder / side / "positions.csv"):
            if row["date"] in shown:
                columns = ("date", "fund", "units", "price_usd", "usd_to_cad")
                lines.append(",".join(row[c] for c in columns))
        lines += [
            "",
            f"{side.upper()} ENTRIES",
            "id,kind,trade_date,settle_date,fund,units,cash_usd",
        ]
        for row in read(folder / side / "entries.csv"):
            if row[date_used] <= day:
                lines.append(letter + ",".join(row.values()))
    return "\n".join(lines)


def ask(client: anthropic.Anthropic, question: str) -> dict:
    """Send one question to Claude and return its answer with the tokens used."""
    reply = client.messages.parse(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=RULES,
        messages=[{"role": "user", "content": question}],
        output_format=Answer,
    )
    if reply.parsed_output is None:
        raise ValueError(f"Claude did not finish its answer (reason: {reply.stop_reason}).")
    return {
        "model": MODEL,
        "rules": RULES,
        "question": question,
        "answer": reply.parsed_output.model_dump(),
        "tokens_in": reply.usage.input_tokens,
        "tokens_out": reply.usage.output_tokens,
    }


def cost(results: list[dict]) -> Decimal:
    """Work out what the answers cost in US dollars."""
    tokens_in = sum(r["tokens_in"] for r in results)
    tokens_out = sum(r["tokens_out"] for r in results)
    return (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1_000_000


def explain(client: anthropic.Anthropic, data: Path, questions: dict[str, str]) -> list[dict]:
    """Ask about each case and save every answer as soon as it arrives.

    An answer we already paid for is used again if nothing about the question,
    the rules or the model has changed. Returns only the new answers.
    """
    path = data / "results" / "explanations.json"
    saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    new = []
    for case, question in questions.items():
        old = saved.get(case)
        if old and (old["model"], old["rules"], old["question"]) == (MODEL, RULES, question):
            result = old
        else:
            result = ask(client, question)
            new.append(result)
            saved[case] = result
            path.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
        print(f"{case}: {result['answer']['cause']}")
        if len(questions) == 1:
            print(json.dumps(result["answer"], indent=2))
    return new


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask Claude to explain the differences.")
    parser.add_argument("--data", type=Path, default=Path("data"), help="folder to work in")
    parser.add_argument("--case", help="ask about one case only, for example case_12")
    parser.add_argument("--show", action="store_true", help="print the question, do not send it")
    args = parser.parse_args()

    days = find_questions(args.data)
    if args.case:
        if args.case not in days:
            sys.exit(f"{args.case} has nothing to explain.")
        days = {args.case: days[args.case]}
    questions = {case: write_question(args.data, case, day) for case, day in days.items()}

    if args.show:
        print("\n\n".join(questions.values()))
        return

    load_dotenv(Path(".env"))  # puts the API key where the anthropic library looks for it
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("No API key found. Put ANTHROPIC_API_KEY=your-key in a file called .env")
    try:
        new = explain(anthropic.Anthropic(), args.data, questions)
    except (anthropic.AnthropicError, ValueError) as error:
        sys.exit(f"Stopped. Answers received so far are saved. {error}")
    print(f"{len(new)} new answers, about US${cost(new):.4f}")


if __name__ == "__main__":
    main()
