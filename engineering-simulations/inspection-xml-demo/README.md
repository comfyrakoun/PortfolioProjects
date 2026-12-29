# Inspection XML Normalizer

An independently recreated educational portfolio demo. AI-assisted, using a completely fictional XML schema and synthetic records. This is not an employer's code, a production deployment, or proof of a particular person's independent coding competency.

## What it demonstrates

A command-line data ingestion workflow that validates a deliberately small inspection schema, computes exact decimal deviations, checks simple symmetric tolerances, and exports normalized results. It is a starting point for discussion of data validation, traceability, deterministic computations, and safe file handling.

```text
Synthetic XML → schema and numeric checks → decimal deviation → CSV or JSON
                     ↓
                 reject invalid input (no export)
```

## Run locally

Requires Python 3.10+; no third-party packages. Run the following from this repository's root in a shell:

```sh
python3 inspection_xml.py examples/inspection.xml --format json -o inspection_results.json
python3 inspection_xml.py examples/inspection.xml --format csv -o inspection_results.csv
python3 -m unittest discover -s tests -v
```

The output filenames must not already exist; choose a fresh filename for subsequent runs. The CLI reports five converted measurements for the bundled example. The expected status sequence is PASS, FAIL, PASS, PASS, FAIL.

## Input contract

UTF-8 XML, maximum 1,000,000 bytes, with an `inspection` root containing at least one empty `measurement` element. Each row has exactly five required attributes:

```xml
<inspection>
  <measurement id="SAMPLE-001" unit="mm" nominal="10.0" tolerance="0.1" actual="10.1"/>
</inspection>
```

IDs must be unique and match an ASCII letter/digit followed by at most 63 letters, digits, underscores, or hyphens. Units are either `mm` or `in`. Decimal values support at most 12 digits before and 9 digits after the decimal point and an optional leading minus sign. Exponents, NaN, infinities, negative tolerances, and unsupported units are rejected. XML declarations beginning with `<!` (including DTDs, comments and CDATA) are rejected. Non-UTF-8 input is rejected.

## Output contract

One row per input measurement, in order. Columns: id, unit, nominal, tolerance, actual, deviation, status. Numerical values are plain exact decimal strings (JSON strings, CSV text), not floating-point values. Computation is decimal subtraction followed by the inclusive test:

```text
deviation = actual − nominal
PASS when |deviation| ≤ tolerance; FAIL otherwise
```

No unit conversion is performed. Each measurement uses its stated unit throughout.

Exit code 0 means conversion succeeded, including valid measurements with FAIL statuses. Exit code 1 indicates rejected data, output collision, or I/O failure. Exit code 2 indicates invalid CLI arguments. Validation completes before creating output; even one invalid row prevents export. Existing outputs are never overwritten, and the input is never modified.

## Verification and limitations

The included unittest suite invokes the actual CLI in subprocesses, covering exact upper/lower boundaries, zero tolerance, a large precise boundary, failing measurements, JSON/CSV parity, malformed XML, duplicated IDs, numeric rejection, unsupported structure/units, encoding/size, and preservation of source and existing destination files.

This example implements only numerical bilateral limits, not geometric tolerancing, uncertainty budgets, sampling rules, measurement system analysis, process control, vendor/XML interoperability, or compliance/certification. It is not suitable for releasing parts or making safety-critical decisions. XML handling is intentionally restricted and not a general-purpose untrusted-data service. A file-system failure during writing can leave a new partial output; there is no transactional durability guarantee. No real measurements, data, or performance claims are included.
