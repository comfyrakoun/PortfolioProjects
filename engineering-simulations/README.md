# Engineering simulations

A collection of independently recreated, AI-assisted educational demonstrations inspired by engineering automation, metrology, and scientific computing. Every fixture is invented; no employer source code, drawings, inspection data, credentials, or internal systems are included. These projects are reproducible learning examples, not production deployments or proof of individual independent coding mastery.

| Demo | Concepts | Verified sample | Automated tests |
| --- | --- | --- | ---: |
| [Inspection XML Normalizer](inspection-xml-demo/) | XML validation, exact decimal tolerances, CSV/JSON export | 3 passing, 2 failing synthetic measurements | 11 |
| [Work-order Readiness](work-order-demo/) | SQLite, validation, read-only reporting, filtering | 1 ready, 2 pending, 1 blocked synthetic jobs | 8 |
| [Radial Boundary Geometry](geometry-demo/) | Analytic geometry, SVG visualization, numerical boundaries | 5 of 7 synthetic points in the band | 7 |
| [Cosmology Lab](cosmology-demo/) | Numerical integration, physical modeling, CSV pipeline | Illustrative model age 13.467 Gyr | 12 |

All 38 tests passed in the development environment on December 28, 2026 (US Central time). Each demo uses Python's standard library and includes run instructions, tests, and limitations. Use a fresh output path and disposable data. No operational quality, safety, or scientific measurement claims are made.

## Start here

Open a demo README, run the commands from its directory, inspect the outputs, then rerun its tests. The projects intentionally emphasize small, independently checkable calculations and failure cases.
