"""Educational flat matter + cosmological-constant cosmology, with no dependencies."""
import argparse
import csv
import math
from pathlib import Path
import sys
from dataclasses import dataclass

C_KM_S = 299_792.458
MPC_KM = 3.0856775814913673e19
SECONDS_PER_GYR = 365.25 * 24 * 3600 * 1e9


@dataclass(frozen=True)
class FlatLCDM:
    h0: float = 70.0
    omega_m: float = 0.3

    def __post_init__(self):
        if not math.isfinite(self.h0) or not 10 <= self.h0 <= 200:
            raise ValueError("H0 must be finite and between 10 and 200 km/s/Mpc")
        if not math.isfinite(self.omega_m) or not 0.01 <= self.omega_m <= 1:
            raise ValueError("Omega_m must be finite and between 0.01 and 1")

    @property
    def omega_lambda(self):
        return 1 - self.omega_m

    @property
    def hubble_time_gyr(self):
        return MPC_KM / self.h0 / SECONDS_PER_GYR

    @staticmethod
    def _check_z(redshift):
        if not math.isfinite(redshift) or not 0 <= redshift <= 20:
            raise ValueError("redshift must be finite and between 0 and 20")

    def age_gyr(self, redshift):
        """Cosmic age at emission under the matter + Lambda model."""
        self._check_z(redshift)
        a = 1 / (1 + redshift)
        if self.omega_lambda == 0:
            dimensionless_age = (2 / 3) * a ** 1.5
        else:
            lam = self.omega_lambda
            dimensionless_age = (2 / (3 * math.sqrt(lam))) * math.asinh(
                math.sqrt(lam / self.omega_m) * a ** 1.5
            )
        return self.hubble_time_gyr * dimensionless_age

    def comoving_distance_mpc(self, redshift, intervals=2048):
        """Line-of-sight comoving distance via composite Simpson quadrature."""
        self._check_z(redshift)
        if type(intervals) is not int or intervals < 2 or intervals % 2:
            raise ValueError("intervals must be an even integer >= 2")
        if redshift == 0:
            return 0.0
        h = redshift / intervals

        def integrand(z):
            return 1 / math.sqrt(self.omega_m * (1 + z) ** 3 + self.omega_lambda)

        total = integrand(0) + integrand(redshift)
        total += 4 * math.fsum(integrand(i * h) for i in range(1, intervals, 2))
        total += 2 * math.fsum(integrand(i * h) for i in range(2, intervals, 2))
        return C_KM_S / self.h0 * h / 3 * total

    def evaluate(self, redshift):
        age = self.age_gyr(redshift)
        distance = self.comoving_distance_mpc(redshift)
        return {
            "age_at_emission_gyr": age,
            "lookback_time_gyr": self.age_gyr(0) - age,
            "comoving_distance_mpc": distance,
            "luminosity_distance_mpc": distance * (1 + redshift),
            "angular_diameter_distance_mpc": distance / (1 + redshift),
        }


FIELDS = [
    "label", "redshift", "h0_km_s_mpc", "omega_m", "omega_lambda",
    "age_at_emission_gyr", "lookback_time_gyr", "comoving_distance_mpc",
    "luminosity_distance_mpc", "angular_diameter_distance_mpc",
]


def read_cases(path):
    cases = []
    labels = set()
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != ["label", "redshift"]:
            raise ValueError("input header must be exactly label,redshift")
        for number, row in enumerate(reader, 2):
            try:
                if None in row:
                    raise ValueError("too many columns")
                label = row["label"]
                if not label or not label.strip() or label in labels:
                    raise ValueError("label must be nonempty and unique")
                if label.lstrip().startswith(("=", "+", "-", "@")):
                    raise ValueError("label must not begin with a spreadsheet formula marker")
                redshift = float(row["redshift"])
                FlatLCDM._check_z(redshift)
            except (ValueError, TypeError) as exc:
                raise ValueError(f"input row {number}: {exc}") from exc
            cases.append((label, redshift))
            labels.add(label)
    if not cases:
        raise ValueError("input must contain at least one case")
    return cases


def make_rows(cases, model):
    for label, z in cases:
        result = model.evaluate(z)
        yield {
            "label": label,
            "redshift": format(z, ".12g"),
            "h0_km_s_mpc": format(model.h0, ".12g"),
            "omega_m": format(model.omega_m, ".12g"),
            "omega_lambda": format(model.omega_lambda, ".12g"),
            **{key: f"{value:.6f}" for key, value in result.items()},
        }


def write_rows(stream, rows):
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV with label,redshift columns")
    parser.add_argument("-o", "--output", type=Path, help="new output CSV; default stdout")
    parser.add_argument("--h0", type=float, default=70, help="H0 in km/s/Mpc")
    parser.add_argument("--omega-m", type=float, default=0.3, help="matter density fraction")
    args = parser.parse_args(argv)
    try:
        model = FlatLCDM(args.h0, args.omega_m)
        # Validate and compute all rows before creating an output file.
        rows = list(make_rows(read_cases(args.input), model))
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="") as stream:
                write_rows(stream, rows)
        else:
            write_rows(sys.stdout, rows)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
