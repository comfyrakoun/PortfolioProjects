"""Convert a small, invented inspection XML format to JSON or CSV."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import io
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

MAX_BYTES = 1_000_000
FIELDS = ("id", "unit", "nominal", "tolerance", "actual", "deviation", "status")
NUMBER = re.compile(r"-?[0-9]{1,12}(?:\.[0-9]{1,9})?")
IDENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
UNITS = {"mm", "in"}


def number(value: str, field: str) -> Decimal:
    if not NUMBER.fullmatch(value):
        raise ValueError(f"{field}: expected bounded plain decimal")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field}: invalid decimal") from exc
    if not parsed.is_finite():
        raise ValueError(f"{field}: expected finite decimal")
    return parsed


def normalized(value: Decimal) -> str:
    """Plain, exact decimal; remove insignificant trailing zeros and negative zero."""
    return "0" if value == 0 else format(value.normalize(), "f")


def load(path: Path) -> list[dict[str, str]]:
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("input exceeds 1 MB limit")
    # Restrict encoding so disallowed declarations cannot evade this check.
    decoded = data.decode("utf-8")
    if "<!" in decoded:
        raise ValueError("declarations, comments and CDATA are not supported")
    root = ET.fromstring(decoded)
    if root.tag != "inspection" or root.attrib or (root.text or "").strip():
        raise ValueError("expected a plain inspection root")
    if not len(root):
        raise ValueError("inspection must contain at least one measurement")
    records = []
    seen = set()
    required = {"id", "unit", "nominal", "tolerance", "actual"}
    for index, node in enumerate(root, 1):
        if (node.tag != "measurement" or set(node.attrib) != required or len(node)
                or (node.text or "").strip() or (node.tail or "").strip()):
            raise ValueError(f"row {index}: expected a measurement with exactly {sorted(required)}")
        ident = node.attrib["id"]
        unit = node.attrib["unit"]
        if not IDENT.fullmatch(ident) or ident in seen:
            raise ValueError(f"row {index}: invalid or duplicate id")
        seen.add(ident)
        if unit not in UNITS:
            raise ValueError(f"row {index}: unsupported unit")
        try:
            nominal, tolerance, actual = (number(node.attrib[key], key)
                                          for key in ("nominal", "tolerance", "actual"))
        except ValueError as exc:
            raise ValueError(f"row {index}: {exc}") from exc
        if tolerance < 0:
            raise ValueError(f"row {index}: negative tolerance")
        deviation = actual - nominal
        records.append({
            "id": ident,
            "unit": unit,
            "nominal": normalized(nominal),
            "tolerance": normalized(tolerance),
            "actual": normalized(actual),
            "deviation": normalized(deviation),
            "status": "PASS" if abs(deviation) <= tolerance else "FAIL",
        })
    return records


def render(records: list[dict[str, str]], format_name: str) -> str:
    if format_name == "json":
        return json.dumps(records, indent=2) + "\n"
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return output.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--format", choices=("json", "csv"), default="json")
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("source and output must differ")
        records = load(args.source)
        result = render(records, args.format)
        # Exclusive creation refuses to overwrite any existing file or symlink.
        with args.output.open("x", encoding="utf-8", newline="") as destination:
            destination.write(result)
    except (ValueError, ET.ParseError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Converted {len(records)} measurements")
    return 0


if __name__ == "__main__":
    sys.exit(main())
