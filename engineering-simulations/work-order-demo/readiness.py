"""Educational, synthetic SQLite work-order reporting simulation."""
import argparse
import json
import sqlite3
from datetime import date
from pathlib import Path

SEED = [
    ("DEMO-001", "Sample assembly", "2026-01-01", "2026-01-12", 2, 2, 0),
    ("DEMO-002", "Sample bracket", "2026-01-05", "2026-01-20", 4, 2, 0),
    ("DEMO-003", "Sample spacer", "2026-01-08", "2026-01-18", 3, 2, 1),
    ("DEMO-004", "Sample housing", "2026-01-15", "2026-02-01", 3, 0, 0),
    ("DEMO-005", "Sample sleeve", "2026-01-21", "2026-02-05", 1, 1, 0),
]

SCHEMA = """
CREATE TABLE jobs (
    job_id TEXT PRIMARY KEY NOT NULL,
    description TEXT NOT NULL,
    opened TEXT NOT NULL,
    due TEXT NOT NULL,
    required INTEGER NOT NULL CHECK(required > 0),
    passed INTEGER NOT NULL CHECK(passed >= 0),
    failed INTEGER NOT NULL CHECK(failed >= 0),
    CHECK (passed + failed <= required),
    CHECK (due >= opened)
);
"""

def parse_date(value):
    try:
        parsed = date.fromisoformat(value)
        if str(parsed) != value:
            raise ValueError()
        return parsed
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected YYYY-MM-DD") from exc


def init_db(path):
    # Exclusive creation prevents overwriting an existing file.
    with Path(path).open("xb"):
        pass
    try:
        with sqlite3.connect(path) as conn:
            conn.executescript(SCHEMA)
            conn.executemany("INSERT INTO jobs VALUES (?, ?, ?, ?, ?, ?, ?)", SEED)
    except Exception:
        Path(path).unlink(missing_ok=True)
        raise


def report(path, as_of, status=None, overdue_only=False):
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(uri, uri=True) as conn:
        conn.row_factory = sqlite3.Row
        query = """
        WITH readiness AS (
            SELECT job_id, description, opened, due, required, passed, failed,
                CASE WHEN failed > 0 THEN 'blocked'
                     WHEN passed = required THEN 'ready'
                     ELSE 'pending' END AS status,
                CAST(julianday(?) - julianday(opened) AS INTEGER) AS age_days,
                CASE WHEN due < ? THEN 1 ELSE 0 END AS overdue
            FROM jobs WHERE opened <= ?
        )
        SELECT * FROM readiness
        WHERE (? IS NULL OR status = ?) AND (? = 0 OR overdue = 1)
        ORDER BY due, job_id
        """
        rows = [dict(row) for row in conn.execute(query, (
            str(as_of), str(as_of), str(as_of), status, status, int(overdue_only)
        ))]
    counts = {state: sum(r["status"] == state for r in rows)
              for state in ("ready", "pending", "blocked")}
    return {
        "as_of": str(as_of),
        "summary": {
            "total": len(rows), **counts,
            "past_due_date": sum(r["overdue"] for r in rows),
            "average_age_days": (round(sum(r["age_days"] for r in rows) / len(rows), 1)
                                 if rows else None),
        },
        "jobs": rows,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="create a fresh synthetic database")
    init.add_argument("database")
    run = sub.add_parser("report", help="read a synthetic snapshot")
    run.add_argument("database")
    run.add_argument("--as-of", type=parse_date, required=True)
    run.add_argument("--status", choices=["ready", "pending", "blocked"])
    run.add_argument("--overdue-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            init_db(args.database)
            print("Created synthetic database.")
        else:
            print(json.dumps(report(args.database, args.as_of, args.status, args.overdue_only),
                             indent=2))
    except (OSError, sqlite3.Error) as exc:
        parser.exit(1, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
