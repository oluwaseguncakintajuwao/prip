"""Let a person accept, edit or reject each of Claude's explanations.

Every decision is added to data/results/reviews.jsonl with the reviewer's name
and the time. Nothing in that file is changed or deleted. If a case is reviewed
again, the newest decision counts and the older one stays as a record.

Run it with:  python -m prip.review --name Olu
"""

import argparse
import contextlib
import json
from datetime import datetime
from pathlib import Path

from prip.explain import find_questions, write_question

with contextlib.suppress(ImportError):  # not available on Windows
    import readline  # noqa: F401, lets the arrow keys work while you type

DECISIONS = {"a": "accepted", "e": "edited", "r": "rejected"}


def load_answers(data: Path) -> dict[str, dict]:
    """Return Claude's answers that belong to the current test months."""
    path = data / "results" / "explanations.json"
    if not path.exists():
        return {}
    saved = json.loads(path.read_text(encoding="utf-8"))
    return {
        case: saved[case]
        for case, day in find_questions(data).items()
        if case in saved and saved[case]["question"] == write_question(data, case, day)
    }


def load_reviews(data: Path) -> dict[str, dict]:
    """Return the newest decision for each case, if it is about the current answer."""
    path = data / "results" / "reviews.jsonl"
    if not path.exists():
        return {}
    answers = load_answers(data)
    newest = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        review = json.loads(line)
        newest[review["case"]] = review
    return {
        case: review
        for case, review in newest.items()
        if case in answers and answers[case]["answer"] == review["answer"]
    }


def save_review(data: Path, review: dict) -> None:
    """Add one decision to the end of the file."""
    with (data / "results" / "reviews.jsonl").open("a", encoding="utf-8") as file:
        file.write(json.dumps(review) + "\n")


def summary(result: dict) -> str:
    """Show the differences, the entries Claude points to, and its answer."""
    question, answer = result["question"], result["answer"]
    differences = question.split("DIFFERENCES\n")[1].split("\n\n")[0]
    entries = [
        line for line in question.splitlines() if line.split(",")[0] in set(answer["entries"])
    ]
    return "\n".join(
        [
            question.splitlines()[0],
            differences,
            "",
            "Entries Claude points to:",
            *(entries or ["none"]),
            "",
            f"Claude: {answer['explanation']}",
            f"Cause: {answer['cause']}   Fund: {answer['fund']}   Action: {answer['action']}",
        ]
    )


def ask_for(text: str) -> str:
    """Ask until something is typed."""
    while True:
        reply = input(text).strip()
        if reply:
            return reply


def decide(result: dict) -> dict | None:
    """Ask for a decision on one explanation. Returns None to stop reviewing."""
    while True:
        choice = input("\n[a]ccept  [e]dit  [r]eject  [f]ull records  [q]uit: ").strip().lower()
        if choice == "q":
            return None
        if choice == "f":
            print("\n" + result["question"])
        if choice in DECISIONS:
            break

    explanation, reason = result["answer"]["explanation"], ""
    if choice == "e":
        reason = ask_for("What was wrong? ")
        explanation = ask_for("Write the correct explanation: ")
    if choice == "r":
        reason = ask_for("Why do you reject it? ")
        explanation = ""
    return {"decision": DECISIONS[choice], "reason": reason, "final_explanation": explanation}


def review_all(data: Path, name: str, only: str | None = None) -> int:
    """Go through the explanations that have no decision yet. Returns how many were done."""
    answers, reviews = load_answers(data), load_reviews(data)
    waiting = [only] if only else [case for case in answers if case not in reviews]
    done = 0
    for case in waiting:
        print(f"\n{'=' * 70}\n{case} ({done + 1} of {len(waiting)})\n")
        print(summary(answers[case]))
        decision = decide(answers[case])
        if decision is None:
            break
        time = datetime.now().astimezone().isoformat(timespec="seconds")
        saved = {"case": case, "reviewer": name, "time": time, **decision}
        save_review(data, {**saved, "answer": answers[case]["answer"]})
        done += 1
    return done


def main() -> None:
    parser = argparse.ArgumentParser(description="Accept, edit or reject Claude's explanations.")
    parser.add_argument("--data", type=Path, default=Path("data"), help="folder to work in")
    parser.add_argument("--name", required=True, help="who is reviewing")
    parser.add_argument("--case", help="review one case, even if it already has a decision")
    args = parser.parse_args()

    answers = load_answers(args.data)
    if not answers:
        parser.exit(1, "No answers to review. Run python -m prip.explain first.\n")
    if args.case and args.case not in answers:
        parser.exit(1, f"There is no answer for {args.case}.\n")
    try:
        review_all(args.data, args.name, args.case)
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Your earlier decisions are saved.")
    reviews = load_reviews(args.data)
    print(f"\n{len(reviews)} of {len(answers)} explanations have a decision.")


if __name__ == "__main__":
    main()
