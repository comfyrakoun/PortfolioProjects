import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "inspection_xml.py"
EXAMPLE = ROOT / "examples" / "inspection.xml"
ROW = '<measurement id="X" unit="mm" nominal="10" tolerance="0.1" actual="10.1"/>'


class CLITest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.source = self.folder / "input.xml"
        self.output = self.folder / "result.txt"

    def invoke(self, source=None, output=None, format_name="json"):
        return subprocess.run(
            [sys.executable, str(PROGRAM), str(source or self.source), "-o",
             str(output or self.output), "--format", format_name],
            capture_output=True, text=True, check=False,
        )

    def reject(self, xml):
        self.source.write_text(xml, encoding="utf-8")
        result = self.invoke()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Error:", result.stderr)
        self.assertFalse(self.output.exists())

    def test_example_json(self):
        original = EXAMPLE.read_bytes()
        result = self.invoke(source=EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads(self.output.read_text())
        self.assertEqual([r["status"] for r in rows],
                         ["PASS", "FAIL", "PASS", "PASS", "FAIL"])
        self.assertEqual([r["deviation"] for r in rows],
                         ["0.1", "-0.101", "-0.005", "0", "0.251"])
        self.assertEqual(EXAMPLE.read_bytes(), original)

    def test_csv_matches_json(self):
        self.assertEqual(self.invoke(source=EXAMPLE).returncode, 0)
        csv_path = self.folder / "other.csv"
        self.assertEqual(self.invoke(source=EXAMPLE, output=csv_path, format_name="csv").returncode, 0)
        self.assertEqual(list(csv.DictReader(io.StringIO(csv_path.read_text()))),
                         json.loads(self.output.read_text()))

    def test_existing_destination_protected(self):
        self.output.write_text("preserve me")
        result = self.invoke(source=EXAMPLE)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.output.read_text(), "preserve me")

    def test_same_path_protected(self):
        self.source.write_text("<inspection>" + ROW + "</inspection>")
        original = self.source.read_bytes()
        self.assertEqual(self.invoke(output=self.source).returncode, 1)
        self.assertEqual(self.source.read_bytes(), original)

    def test_invalid_numbers(self):
        for value in ["NaN", "Infinity", "1e3", "-0.1", "", "abc", "0.1234567890", "1234567890123"]:
            with self.subTest(value=value):
                self.reject("<inspection>" + ROW.replace('tolerance="0.1"', f'tolerance="{value}"') + "</inspection>")

    def test_invalid_structure(self):
        for xml in ["<wrong/>", "<inspection/>", "<inspection>", "<inspection>bad" + ROW + "</inspection>",
                    "<inspection>" + ROW + ROW + "</inspection>",
                    "<inspection>" + ROW.replace(' unit="mm"', "") + "</inspection>",
                    "<inspection>" + ROW.replace('unit="mm"', 'unit="kg"') + "</inspection>",
                    "<inspection>" + ROW.replace('id="X"', 'id=""') + "</inspection>"]:
            with self.subTest(xml=xml):
                self.reject(xml)

    def test_dtd_and_entities(self):
        self.reject('<!DOCTYPE inspection [<!ENTITY x "10">]><inspection>' + ROW + '</inspection>')

    def test_large_input(self):
        self.reject(" " * 1_000_001)

    def test_non_utf8(self):
        self.source.write_bytes(b"\xff\xfe")
        self.assertEqual(self.invoke().returncode, 1)
        self.assertFalse(self.output.exists())

    def test_invalid_row_is_atomic(self):
        self.reject("<inspection>" + ROW + ROW.replace('id="X"', 'id="Y"').replace('actual="10.1"', 'actual="no"') + "</inspection>")

    def test_exact_limits(self):
        self.source.write_text("<inspection>" + ROW.replace('nominal="10"', 'nominal="999999999999.999999998"')
                               .replace('tolerance="0.1"', 'tolerance="0.000000001"')
                               .replace('actual="10.1"', 'actual="999999999999.999999999"') + "</inspection>")
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        row = json.loads(self.output.read_text())[0]
        self.assertEqual(row["status"], "PASS")
        self.assertEqual(row["deviation"], "0.000000001")


if __name__ == "__main__":
    unittest.main()
