# Cosmology Lab: from redshift to cosmic time

An independently recreated, AI-assisted educational portfolio showcase inspired by personal astronomy and scientific-computing interests. It is not a copy of previous code, a catalog of astronomical observations, or new observational research.

## What this demonstrates

- Translate physical assumptions into a numerical model with explicit units.
- Calculate cosmic age, lookback time, and three different cosmological distance measures.
- Process a deliberately synthetic CSV dataset through a reproducible command-line interface.
- Check computation against analytic limits, convergence, invariants, and end-to-end tests.

The input values are hand-selected redshifts, not observed galaxies or fitted measurements. The project uses only Python's standard library. No API keys, employer data, or external assets are needed.

## Run locally

Python 3.10+; no installation of dependencies is necessary.

```bash
python3 cosmology.py data/synthetic_redshifts.csv
python3 cosmology.py data/synthetic_redshifts.csv --output results.csv
python3 cosmology.py data/synthetic_redshifts.csv --h0 67.4 --omega-m 0.315
python3 -m unittest discover -s tests -v
```

The CLI refuses to overwrite files (including its own input); use a fresh output filename for each saved run. Redirecting stdout in your shell is separate from the CLI's overwrite protection.

## Model

Assume a spatially flat Friedmann-Lemaître-Robertson-Walker universe with only nonrelativistic matter and a cosmological constant.

- Hubble constant: H0 = 70 km/s/Mpc by default.
- Matter density fraction: Omega_m = 0.3.
- Cosmological constant density fraction: Omega_lambda = 1 - Omega_m.
- Speed of light: c = 299,792.458 km/s.

These are illustrative parameters, not inferred from the synthetic inputs. Redshift z corresponds to scale factor a = 1/(1+z).

The dimensionless expansion function is:

`E(z) = sqrt(Omega_m * (1+z)^3 + Omega_lambda)`

The age of the universe at scale factor a is:

`t(a) = (1/H0) * integral(0..a) da' / [a' sqrt(Omega_m/a'^3 + Omega_lambda)]`

With only matter and Lambda this integral has a closed form for Omega_lambda > 0:

`t(a) = 2/(3 H0 sqrt(Omega_lambda)) * asinh(sqrt(Omega_lambda/Omega_m) * a^(3/2))`

The matter-only limit (Omega_m=1) instead is `t(a) = 2 a^(3/2)/(3 H0)`. The implementation converts the inverse Hubble constant into billions of Julian years (Gyr). Lookback time is `t(1)-t(a)`.

Line-of-sight comoving distance in Mpc is calculated by composite Simpson quadrature over 2,048 uniform intervals:

`D_C(z) = (c/H0) * integral(0..z) dz'/E(z')`

In this flat model, luminosity distance is `D_L=(1+z)*D_C`, and angular-diameter distance is `D_A=D_C/(1+z)`. These distances describe different observational relationships and are not interchangeable.

## Example results

Default parameters; rounded here to three decimals.

| Synthetic redshift | Age at emission (Gyr) | Lookback time (Gyr) | Comoving distance (Mpc) |
|---:|---:|---:|---:|
| 0 | 13.467 | 0.000 | 0.000 |
| 0.5 | 8.426 | 5.041 | 1,888.625 |
| 1 | 5.752 | 7.715 | 3,303.829 |
| 2 | 3.227 | 10.240 | 5,179.862 |
| 10 | 0.466 | 13.001 | 9,440.250 |
| 20 | 0.177 | 13.290 | 10,742.297 |

At z=2, this model says emission happened when the universe was about 3.23 Gyr old, and the elapsed time to today is about 10.24 Gyr. Comoving distance (5.18 Gpc) is not obtained by multiplying lookback time by c: the universe expands during propagation.

The included `data/example_results.csv` is the generated default run, including the parameter metadata and all distance measures.

## Verification and limitations

12 automated tests pass on Python 3.12.16 in the development environment. The tests compare distances to an analytic matter-only solution to within 0.0001 Mpc for the sampled test redshifts, check quadrature convergence against 4,096 intervals for the default model, test monotonicity and distance reciprocity, validate parameters, and exercise actual CLI subprocesses and file protections.

Input validation is intentionally bounded: 0 <= z <= 20, 10 <= H0 <= 200, 0.01 <= Omega_m <= 1. The matter-only analytic check and default-model convergence results are not a blanket accuracy guarantee across every possible parameter combination.

The model neglects radiation, massive-neutrino effects, curvature, inhomogeneity and peculiar velocities; the missing radiation contribution matters increasingly toward earlier epochs. Integrating the idealized model back to a=0 is a mathematical extrapolation, not a full description of the early universe. It is inappropriate for CMB-era calculations, precision inference, or real-object distance estimation without an appropriate model, observational uncertainties, and calibration. Printed digits are reproducibility aids, not scientific measurement uncertainty.

## Repository layout

- `cosmology.py`: equations, numerical integration, input checks and CLI.
- `data/synthetic_redshifts.csv`: nine explicitly hypothetical cases.
- `data/example_results.csv`: model-generated output for the default parameters.
- `tests/test_cosmology.py`: independent analytic and behavior checks.
- `.gitignore`: ignores local Python bytecode and default output file.
