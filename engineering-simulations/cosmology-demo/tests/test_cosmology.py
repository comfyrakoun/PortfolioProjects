import csv
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from cosmology import C_KM_S, FlatLCDM

ROOT = Path(__file__).resolve().parents[1]


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.model = FlatLCDM()

    def test_today(self):
        result = self.model.evaluate(0)
        self.assertGreater(result["age_at_emission_gyr"], 13)
        self.assertLess(result["age_at_emission_gyr"], 14)
        self.assertEqual(result["lookback_time_gyr"], 0)
        self.assertEqual(result["comoving_distance_mpc"], 0)

    def test_matter_only_analytic_solution(self):
        model = FlatLCDM(70, 1)
        for z in [0, 0.1, 1, 5, 20]:
            with self.subTest(redshift=z):
                self.assertAlmostEqual(model.age_gyr(z), (2 / 3) * model.hubble_time_gyr * (1 + z) ** -1.5, places=12)
                expected = 2 * C_KM_S / 70 * (1 - 1 / math.sqrt(1 + z))
                self.assertAlmostEqual(model.comoving_distance_mpc(z), expected, delta=0.0001)

    def test_distance_quadrature_convergence(self):
        for z in [0.1, 1, 5, 20]:
            with self.subTest(redshift=z):
                a = self.model.comoving_distance_mpc(z, 2048)
                b = self.model.comoving_distance_mpc(z, 4096)
                self.assertAlmostEqual(a, b, delta=0.0001)

    def test_age_decreases_and_distances_increase(self):
        zs = [0, 0.1, 1, 2, 5, 10, 20]
        ages = [self.model.age_gyr(z) for z in zs]
        dc = [self.model.comoving_distance_mpc(z) for z in zs]
        self.assertTrue(all(a > b for a, b in zip(ages, ages[1:])))
        self.assertTrue(all(a < b for a, b in zip(dc, dc[1:])))

    def test_distance_relations(self):
        z = 2
        result = self.model.evaluate(z)
        self.assertAlmostEqual(result["luminosity_distance_mpc"], result["angular_diameter_distance_mpc"] * (1 + z) ** 2)
        self.assertAlmostEqual(result["age_at_emission_gyr"] + result["lookback_time_gyr"], self.model.age_gyr(0))

    def test_hubble_scaling(self):
        other = FlatLCDM(140)
        self.assertAlmostEqual(other.age_gyr(1), self.model.age_gyr(1) / 2)
        self.assertAlmostEqual(other.comoving_distance_mpc(1), self.model.comoving_distance_mpc(1) / 2)

    def test_low_redshift_limit(self):
        z = 0.00001
        approx = C_KM_S / self.model.h0 * z
        self.assertAlmostEqual(self.model.comoving_distance_mpc(z) / approx, 1, delta=0.00001)

    def test_invalid_parameters(self):
        for h0, om in [(0, .3), (math.inf, .3), (70, 0), (70, 1.1), (70, math.nan)]:
            with self.subTest(h0=h0, omega_m=om), self.assertRaises(ValueError):
                FlatLCDM(h0, om)
        for redshift in [-1, math.inf, math.nan, 21]:
            with self.subTest(redshift=redshift), self.assertRaises(ValueError):
                self.model.evaluate(redshift)
        for intervals in [1, 0, 2.0, 3]:
            with self.assertRaises(ValueError):
                self.model.comoving_distance_mpc(1, intervals)


class CLITests(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "cosmology.py"), *map(str, args)],
                              capture_output=True, text=True)

    def test_synthetic_csv(self):
        source = ROOT / "data/synthetic_redshifts.csv"
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "result.csv"
            result = self.invoke(source, "-o", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            with output.open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 9)
            self.assertEqual(rows[0]["lookback_time_gyr"], "0.000000")
            self.assertEqual(rows[0]["h0_km_s_mpc"], "70")
            self.assertEqual(rows[4]["label"], "half-scale-factor")
            self.assertGreater(float(rows[-1]["lookback_time_gyr"]), 12)
            self.assertEqual(self.invoke(source, "-o", output).returncode, 2)

    def test_invalid_csv_creates_no_output(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "bad.csv"
            output = Path(folder) / "result.csv"
            source.write_text("label,redshift\nvalid,1\ninvalid,nan\n")
            self.assertEqual(self.invoke(source, "-o", output).returncode, 2)
            self.assertFalse(output.exists())

    def test_never_overwrites_source(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "cases.csv"
            source.write_text("label,redshift\nexample,1\n")
            initial = source.read_text()
            self.assertEqual(self.invoke(source, "-o", source).returncode, 2)
            self.assertEqual(source.read_text(), initial)

    def test_stdout_and_alternative_parameters(self):
        result = self.invoke(ROOT / "data/synthetic_redshifts.csv", "--h0", 67.4, "--omega-m", 0.315)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(result.stdout.splitlines()))
        self.assertEqual(rows[0]["h0_km_s_mpc"], "67.4")
        self.assertEqual(rows[0]["omega_m"], "0.315")


if __name__ == "__main__":
    unittest.main()
