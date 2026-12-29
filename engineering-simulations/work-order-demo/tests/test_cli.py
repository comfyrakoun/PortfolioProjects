"""Integration tests using the documented CLI in isolated directories."""
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "readiness.py"


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "demo.sqlite"
        self.assertEqual(self.cli("init", self.db).returncode, 0)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              capture_output=True, text=True)

    def report(self, *args):
        result = self.cli("report", self.db, "--as-of", "2026-01-20", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_summary_and_order(self):
        data = self.report()
        self.assertEqual(data["summary"], {"total": 4, "ready": 1, "pending": 2,
                                           "blocked": 1, "past_due_date": 2,
                                           "average_age_days": 12.8})
        self.assertEqual([r["job_id"] for r in data["jobs"]],
                         ["DEMO-001", "DEMO-003", "DEMO-002", "DEMO-004"])

    def test_filters_and_boundary(self):
        blocked = self.report("--status", "blocked", "--overdue-only")
        self.assertEqual([r["job_id"] for r in blocked["jobs"]], ["DEMO-003"])
        pending = self.report("--status", "pending", "--overdue-only")
        self.assertEqual(pending["summary"]["total"], 0)
        self.assertIsNone(pending["summary"]["average_age_days"])

    def test_invalid_date(self):
        self.assertEqual(self.cli("report", self.db, "--as-of", "2026-02-30").returncode, 2)

    def test_invalid_status(self):
        self.assertEqual(self.cli("report", self.db, "--as-of", "2026-01-20",
                                  "--status", "unknown").returncode, 2)

    def test_missing_database_is_not_created(self):
        absent = Path(self.temp.name) / "absent.sqlite"
        self.assertEqual(self.cli("report", absent, "--as-of", "2026-01-20").returncode, 1)
        self.assertFalse(absent.exists())

    def test_no_overwrite(self):
        before = self.db.read_bytes()
        self.assertEqual(self.cli("init", self.db).returncode, 1)
        self.assertEqual(self.db.read_bytes(), before)

    def test_schema_rejects_inconsistent_counts(self):
        with sqlite3.connect(self.db) as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("UPDATE jobs SET passed = 10 WHERE job_id = 'DEMO-001'")

    def test_report_is_read_only(self):
        before = self.db.read_bytes()
        self.report()
        self.assertEqual(self.db.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
