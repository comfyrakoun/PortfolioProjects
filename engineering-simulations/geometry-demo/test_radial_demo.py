import json
import math
import pathlib
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from radial_demo import analyze, render_svg


class GeometryTests(unittest.TestCase):
    def test_boundaries_inclusive(self):
        result = analyze({"center": [0, 0], "radius": 5, "half_width": 0.5,
                          "points": [[4.5, 0], [5.5, 0], [4.499, 0], [5.501, 0]]})
        self.assertEqual([p["status"] for p in result["points"]],
                         ["within-band", "within-band", "inside-inner", "outside-outer"])

    def test_pythagorean_distance_and_offset(self):
        point = analyze({"center": [2, 2], "radius": 4, "half_width": 1,
                         "points": [[5, 6]]})["points"][0]
        self.assertEqual(point["distance"], 5)
        self.assertEqual(point["radial_offset"], 1)

    def test_zero_width(self):
        result = analyze({"center": [0, 0], "radius": 1, "half_width": 0, "points": [[0, 1], [1.01, 0]]})
        self.assertEqual(result["within_band_count"], 1)

    def test_invalid_inputs(self):
        good = {"center": [0, 0], "radius": 5, "half_width": .5, "points": [[1, 2]]}
        for patch in [{"radius": 0}, {"half_width": 6}, {"points": []},
                      {"points": [[math.nan, 0]]}, {"center": [True, 0]},
                      {"half_width": -1}, {"points": [[1e10, 0]]}, {"radius": "5"}]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                analyze(good | patch)

    def test_svg_is_valid_xml_and_labels(self):
        result = analyze({"center": [0, 0], "radius": 5, "half_width": .5, "points": [[5, 0]]})
        xml = ET.fromstring(render_svg(result))
        self.assertTrue(xml.tag.endswith("svg"))
        self.assertIn("P1: r=5; within-band", "".join(xml.itertext()))
        self.assertIn("1/1", "".join(xml.itertext()))

    def test_tiny_radius_does_not_overflow_svg_scale(self):
        result = analyze({"center": [0, 0], "radius": 1e-320, "half_width": 0, "points": [[0, 0]]})
        svg = render_svg(result)
        self.assertNotIn('"nan"', svg)
        self.assertNotIn('"inf"', svg)
        ET.fromstring(svg)

    def test_cli_writes_and_refuses_overwrite(self):
        root = pathlib.Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            report, svg = pathlib.Path(tmp) / "report.json", pathlib.Path(tmp) / "sample.svg"
            cmd = [sys.executable, str(root / "radial_demo.py"), str(root / "sample.json"),
                   "--report", str(report), "--svg", str(svg)]
            first = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(json.loads(report.read_text())["within_band_count"], 5)
            ET.parse(svg)
            original = report.read_bytes()
            repeat = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(repeat.returncode, 0)
            self.assertEqual(report.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
