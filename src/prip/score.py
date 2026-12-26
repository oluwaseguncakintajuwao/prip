"""Mark the check's results against the answer key.

This is the only place where the results and the answer key meet.

Run it with:  python -m prip.score
"""

import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path


def read(path: Path) -> list[dict]:
    """Read a CSV file into a list of rows."""
    with path.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def score(data: Path) -> list[dict]:
    """Say for each case whether the check got it right."""
    key = json.loads((data / "answer_key.json").read_text(encoding="utf-8"))
    breaks = read(data / "results" / "breaks.csv")
    waiting = read(data / "results" / "waiting.csv")

    marks = []
    for answer in key:
        case = answer["case"]
        found = {
            (b["first_seen"], b["field"], b["fund"], Decimal(b["amount"]))
            for b in breaks
            if b["case_id"] == case
        }
        planted = {
            (answer["first_seen"], d["field"], d["fund"], Decimal(d["amount"]))
            for d in answer.get("differences", [])
        }
        if answer["break"] == "B10":
            # Nothing is wrong, so there should be no break, and the trade
            # should be on the waiting list.
            listed = set()
            for w in waiting:
                if w["case_id"] == case and w["date"] == answer["first_seen"]:
                    listed.add((w["date"], "units", w["fund"], Decimal(w["units"])))
                    listed.add((w["date"], "cash", "", Decimal(w["cash_usd"])))
            right = not found and listed == planted
        else:
            # Clean months have nothing planted, so nothing should be found.
            right = found == planted
        marks.append({"case": case, "break": answer["break"], "right": right})
    return marks


def main() -> None:
    parser = argparse.ArgumentParser(description="Mark the results against the answer key.")
    parser.add_argument("--data", type=Path, default=Path("data"), help="folder to work in")
    args = parser.parse_args()
    marks = score(args.data)
    planted = [m for m in marks if m["break"] != "clean"]
    clean = [m for m in marks if m["break"] == "clean"]
    print(f"Planted breaks handled correctly: {sum(m['right'] for m in planted)} of {len(planted)}")
    print(f"Clean months with a false alarm:  {sum(not m['right'] for m in clean)} of {len(clean)}")
    for mark in marks:
        if not mark["right"]:
            print(f"  Wrong: {mark['case']} ({mark['break']})")


if __name__ == "__main__":
    main()
