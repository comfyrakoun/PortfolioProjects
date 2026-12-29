# Work-order readiness demo

An independent, AI-assisted educational simulation of generic work-order monitoring. All names, quantities, dates and records are invented; this is not an actual employer application, production integration, or evidence of independently verified individual competency.

## What it demonstrates

- A small SQLite model with integrity constraints and synthetic inspection counts.
- Read-only SQL reporting, with parameterized queries and validation.
- Readiness classification, aging calculations, deterministic sorting and filters.
- Command-line integration tests with temporary databases.

## Quick start

Python 3.10 or newer; no third-party packages, credentials, network or installation required.

```sh
python3 readiness.py init demo.sqlite
python3 readiness.py report demo.sqlite --as-of 2026-01-20
python3 readiness.py report demo.sqlite --as-of 2026-01-20 --status blocked --overdue-only
python3 -m unittest discover -s tests -v
```

The `init` command refuses to replace a file. Delete your own disposable database or pick a new filename before repeating initialization.

The unfiltered example reports four jobs (one ready, two pending, one blocked), two past their due dates, and 12.8 average days of age. The filtered example returns one blocked job. Summary statistics describe the selected subset, not the whole database.

## How it works

```text
Synthetic fixture -> SQLite with integrity checks
                             |
                         read-only query
                             |
           date / readiness / due-date filters
                             |
                     JSON summary + rows
```

- **Blocked:** one or more failed checks.
- **Ready:** all required checks passed, with no failures.
- **Pending:** neither blocked nor ready.
- **Past due date:** the due date is strictly earlier than the supplied date, independent of the readiness classification. A ready job is not necessarily shipped or complete.
- **Age:** full calendar days since opening. Jobs opening after the supplied date are excluded.

## Verification

Eight integration tests exercise CLI commands, error exits, filter combinations, due-date boundaries, exclusion of future openings, database constraints, read-only reporting and non-overwriting initialization. To reproduce, run the test command above.

## Limits and extensions

This is a tiny fixed snapshot; the supplied date affects aging and job visibility, not historical inspection state. It does not model inspection revisions, shipment, event history, workflow approvals, actual measurement results, authentication, concurrency or production integrations. It should never be used to make operational quality or delivery decisions. An extension could model timestamped inspection events and compare historical status calculations against independent fixtures.

No external services, employer records, source files or proprietary procedures were used to create the simulation.
