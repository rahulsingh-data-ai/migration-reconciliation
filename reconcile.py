"""Compare two transaction extracts at their declared transaction-ID grain."""

import argparse
import csv
import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent


def transactions(path):
    with Path(path).open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["transaction_id", "account", "amount_cents"]:
            raise ValueError(f"{path}: unexpected CSV header")
        for line, row in enumerate(reader, 2):
            if None in row or not all(value and value.strip() for value in row.values()):
                raise ValueError(f"{path}:{line}: incomplete transaction")
            yield row["transaction_id"], row["account"], int(row["amount_cents"])


def reconcile(source, target):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    try:
        db.execute("CREATE TABLE source (id TEXT PRIMARY KEY, account TEXT, cents INTEGER)")
        db.execute("CREATE TABLE target (id TEXT, account TEXT, cents INTEGER)")
        db.executemany("INSERT INTO source VALUES (?, ?, ?)", transactions(source))
        db.executemany("INSERT INTO target VALUES (?, ?, ?)", transactions(target))
        totals = dict(db.execute("""
            SELECT (SELECT count(*) FROM source) AS source_rows,
                   (SELECT count(*) FROM target) AS target_rows,
                   (SELECT coalesce(sum(cents), 0) FROM source) AS source_cents,
                   (SELECT coalesce(sum(cents), 0) FROM target) AS target_cents
        """).fetchone())
        sql = (HERE / "discrepancies.sql").read_text(encoding="utf-8")
        return {**totals, "discrepancies": [dict(row) for row in db.execute(sql)]}
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=HERE / "data/source.csv")
    parser.add_argument("--target", type=Path, default=HERE / "data/target.csv")
    parser.add_argument("--fail-on-difference", action="store_true")
    args = parser.parse_args()
    report = reconcile(args.source, args.target)
    print(json.dumps(report, indent=2))
    if args.fail_on_difference and report["discrepancies"]:
        raise SystemExit(1)
