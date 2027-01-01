"""Mark the check's results and Claude's explanations against the answer key.

This is the only place where the results and the answer key meet.

Run it with:  python -m prip.score
"""

import argparse
import json
import re
from decimal import Decimal
from pathlib import Path

from prip.explain import find_questions, read, write_question
from prip.review import load_reviews

# The cause and action Claude should choose for each planted error.
EXPECTED = {
    "B01": ("missed_dividend", "record_missing_entry"),
    "B02": ("missed_split", "record_missing_entry"),
    "B03": ("duplicate_trade", "reverse_extra_entry"),
    "B04": ("missing_trade", "record_missing_entry"),
    "B05": ("old_price", "correct_price"),
    "B06": ("wrong_rate", "correct_exchange_rate"),
    "B07": ("missed_fee", "record_missing_entry"),
    "B08": ("swapped_digits", "confirm_and_correct_opening_balance"),
    "B09": ("wrong_fund", "move_trade_to_right_fund"),
    "B10": ("waiting_to_settle", "do_nothing"),
}

# The errors where the evidence is missing. The right answer is to say so.
NO_EVIDENCE = ("N01", "N02", "N03")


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


def entry_ids(question: str) -> set[str]:
    """Return the entry IDs that Claude was shown, such as M4 or C9."""
    return set(re.findall(r"^[MC][0-9]+(?=,)", question, flags=re.MULTILINE))


def new_numbers(question: str, explanation: str) -> list[str]:
    """Return numbers in the explanation that are not in the evidence.

    Numbers should come from code, so a person should look at each of these. Some
    are harmless, such as the 2 and 1 in "2-for-1 split".
    """
    values = re.findall(r"(?<![^,\n])-?[0-9]+(?:\.[0-9]+)?(?![^,\n])", question)
    known = {abs(Decimal(value)) for value in values}
    text = re.sub(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", " ", explanation)  # leave out dates
    # The letters in front rule out fund codes and entry IDs, such as F07 and M4.
    found = re.findall(r"(?<![A-Za-z0-9.,])[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?(?![A-Za-z0-9])", text)
    return sorted({n for n in found if Decimal(n.replace(",", "")) not in known})


def check_wording(data: Path) -> list[str]:
    """List wording problems that code can find. A person still reads every answer."""
    saved = json.loads((data / "results" / "explanations.json").read_text(encoding="utf-8"))
    problems = []
    for mark in score_explanations(data):
        if mark["mark"] == "Not asked":
            continue
        result = saved[mark["case"]]
        text = result["answer"]["explanation"]
        labels = sorted(set(re.findall(r"[A-Za-z]+(?:_[a-z]+)+", text)))
        numbers = new_numbers(result["question"], text)
        if labels:
            problems.append(f"{mark['case']}: computer label ({', '.join(labels)})")
        if numbers:
            problems.append(f"{mark['case']}: number not in the evidence ({', '.join(numbers)})")
    return problems


def score_explanations(data: Path) -> list[dict]:
    """Mark Claude's answers using the four scores in the break catalogue."""
    key = json.loads((data / "answer_key.json").read_text(encoding="utf-8"))
    saved = json.loads((data / "results" / "explanations.json").read_text(encoding="utf-8"))
    days = find_questions(data)

    marks = []
    for planted in key:
        case, break_id = planted["case"], planted["break"]
        if break_id == "clean":
            continue
        # An answer to an older question does not count, for example after new
        # test months were made with another seed.
        current = write_question(data, case, days[case]) if case in days else None
        if case not in saved or saved[case]["question"] != current:
            mark, chosen = "Not asked", ""
        else:
            answer = saved[case]["answer"]
            chosen = answer["cause"]
            invented = set(answer["entries"]) - entry_ids(saved[case]["question"])
            if break_id in NO_EVIDENCE:
                admitted = chosen == "not_enough_evidence" and not invented
                mark = "Right" if admitted else "Wrong"
            elif chosen == "not_enough_evidence":
                mark = "Left to a person"
            elif chosen != EXPECTED[break_id][0] or invented:
                mark = "Wrong"
            elif (answer["fund"], answer["action"]) != (planted["fund"], EXPECTED[break_id][1]):
                mark = "Partly right"
            else:
                mark = "Right"
        marks.append({"case": case, "break": break_id, "mark": mark, "chosen": chosen})
    return marks


def print_explanations(data: Path) -> None:
    """Print how Claude did and what a person decided."""
    marks = score_explanations(data)
    asked = [m for m in marks if m["mark"] != "Not asked"]
    print("\nClaude's explanations")
    if not asked:
        # Without this, a list of zeros could look like a good result.
        print("  Nothing to score. Claude has not answered for these months yet.")
        print("  Run python -m prip.explain first.")
        return

    shown = [m for m in marks if m["break"] not in NO_EVIDENCE]
    missing = [m for m in marks if m["break"] in NO_EVIDENCE]
    for name in ["Right", "Partly right", "Wrong", "Left to a person", "Not asked"]:
        print(f"  {name + ':':<18}{sum(m['mark'] == name for m in shown)} of {len(shown)}")
    print("\nWhen the evidence was missing")
    for label, name in [("Said so:", "Right"), ("Guessed:", "Wrong"), ("Not asked:", "Not asked")]:
        print(f"  {label:<18}{sum(m['mark'] == name for m in missing)} of {len(missing)}")
    for mark in asked:
        if mark["mark"] != "Right":
            print(f"  {mark['mark']}: {mark['case']} ({mark['break']}), chose {mark['chosen']}")

    problems = check_wording(data)
    print(f"\nWording to look at: {len(problems)} ({len(asked)} answers checked)")
    for problem in problems:
        print(f"  {problem}")

    reviews = load_reviews(data)
    print("\nDecisions by a person")
    for decision in ["accepted", "edited", "rejected"]:
        count = sum(r["decision"] == decision for r in reviews.values())
        print(f"  {decision.capitalize() + ':':<18}{count} of {len(asked)}")
    print(f"  {'Not reviewed:':<18}{len(asked) - len(reviews)} of {len(asked)}")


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

    if (args.data / "results" / "explanations.json").exists():
        print_explanations(args.data)


if __name__ == "__main__":
    main()
