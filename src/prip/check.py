"""Run the SQL check on every case and save what it finds.

The comparison itself is in check.sql. This file checks that the records are
complete, runs the SQL and saves the results. It never reads the answer key.

Run it with:  python -m prip.check
"""

import argparse
from pathlib import Path

import duckdb

SQL_FILE = Path(__file__).with_name("check.sql")

# Each query counts problems that would make the comparison unsafe. All of them
# must come back as zero.
DATA_CHECKS = {
    "positions that only one side has": """
        SELECT count(*) FROM (
            SELECT case_id, date, fund FROM positions
            GROUP BY case_id, date, fund
            HAVING count(DISTINCT side) <> 2
        )""",
    "cash balances that only one side has": """
        SELECT count(*) FROM (
            SELECT case_id, date FROM cash
            GROUP BY case_id, date
            HAVING count(DISTINCT side) <> 2
        )""",
    "positions listed more than once": """
        SELECT count(*) FROM (
            SELECT case_id, side, date, fund FROM positions
            GROUP BY case_id, side, date, fund
            HAVING count(*) > 1
        )""",
    "empty values": """
        SELECT
            (SELECT count(*) FROM positions
             WHERE units IS NULL OR price_usd IS NULL OR usd_to_cad IS NULL)
            + (SELECT count(*) FROM cash WHERE cash_usd IS NULL)
        """,
}


def count_from(db: duckdb.DuckDBPyConnection, query: str) -> int:
    """Run a query that returns one number."""
    return db.execute(query).fetchall()[0][0]


def run_check(cases: Path) -> duckdb.DuckDBPyConnection:
    """Load the records, compare them and return the database with the results."""
    db = duckdb.connect()  # a temporary database that lives in memory
    db.execute("SET VARIABLE cases = ?", [str(cases)])
    db.execute(SQL_FILE.read_text(encoding="utf-8"))
    for problem, query in DATA_CHECKS.items():
        count = count_from(db, query)
        if count:
            raise ValueError(f"Stopped, so nothing was saved. Found {count} {problem}.")
    return db


def save(db: duckdb.DuckDBPyConnection, results: Path) -> None:
    """Save the results as CSV files."""
    results.mkdir(parents=True, exist_ok=True)
    queries = {
        "breaks.csv": "SELECT * FROM breaks ORDER BY case_id, first_seen, field, fund",
        "waiting.csv": "SELECT * FROM waiting ORDER BY case_id, date, fund",
        "daily.csv": """
            SELECT * FROM daily WHERE difference <> 0 OR break_amount <> 0
            ORDER BY case_id, date, field, fund""",
    }
    for name, query in queries.items():
        db.sql(query).write_csv(str(results / name))


def main() -> None:
    parser = argparse.ArgumentParser(description="Find the breaks in every case.")
    parser.add_argument("--data", type=Path, default=Path("data"), help="folder to work in")
    args = parser.parse_args()
    db = run_check(args.data / "cases")
    save(db, args.data / "results")
    checked = count_from(db, "SELECT count(DISTINCT case_id) FROM cash")
    broken = count_from(db, "SELECT count(DISTINCT case_id) FROM breaks")
    print(f"{checked} months checked, {broken} with at least one break")
    print(f"Results saved in {args.data}/results")


if __name__ == "__main__":
    main()
