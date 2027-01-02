"""Tests for pinned factual aggregate and validation logic."""
import csv
from pathlib import Path
import tempfile
import unittest
from analysis import aggregate, cumulative, read_groups

HERE = Path(__file__).resolve().parent

class DataTests(unittest.TestCase):
    def setUp(self):
        self.counts = read_groups(HERE / "discoveries_by_year_method.csv")

    def test_pinned_count(self):
        self.assertEqual(sum(self.counts.values()),6488)

    def test_key_years(self):
        rows = dict(cumulative(self.counts))
        self.assertEqual(sum(rows[1992].values()),2)
        self.assertEqual(sum(rows[1993].values()),2)
        self.assertEqual(sum(rows[2008].values()),318)
        self.assertEqual(sum(rows[2016].values()),3441)
        self.assertEqual(rows[2026]["Transit"],4803)
        self.assertEqual(sum(rows[2026].values()),6488)

    def test_cumulative_never_decreases(self):
        prior = 0
        for year, totals in cumulative(self.counts):
            n = sum(totals.values())
            self.assertEqual(n, sum(v for (y,m),v in self.counts.items() if y <= year))
            self.assertGreaterEqual(n,prior)
            prior = n

    def test_five_plot_groups_conserve_data(self):
        for y, totals in cumulative(self.counts):
            major = ("Transit","Radial Velocity","Microlensing","Imaging")
            other = sum(v for m,v in totals.items() if m not in major)
            self.assertEqual(sum(totals[m] for m in major)+other, sum(totals.values()))

    def test_duplicate_name_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.csv"
            p.write_text("pl_name,disc_year,discoverymethod\nX,1992,Transit\nX,1993,Transit\n")
            with self.assertRaises(ValueError):
                aggregate(p)

    def test_missing_year_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.csv"
            p.write_text("pl_name,disc_year,discoverymethod\nX,,Transit\n")
            with self.assertRaises(ValueError):
                aggregate(p)

    def test_independent_group_query_if_present(self):
        if not (HERE / "archive.csv").exists() or not (HERE / "aggregate-check.csv").exists():
            self.skipTest("Live input files not present; run analysis.py --download")
        self.assertEqual(aggregate(HERE / "archive.csv"), read_groups(HERE / "aggregate-check.csv"))
        self.assertEqual(aggregate(HERE / "archive.csv"), self.counts)

if __name__ == "__main__":
    unittest.main()
