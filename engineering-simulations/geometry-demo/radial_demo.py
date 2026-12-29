"""Independent educational radial-boundary illustration; not inspection software."""
from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path
from typing import Any


def finite_number(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("coordinates, radius and half_width must be numbers")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("coordinates, radius and half_width must be finite")
    # This intentionally bounded demo avoids ill-conditioned extremes and overflow.
    if abs(result) > 1e9:
        raise ValueError("values must have magnitude <= 1e9")
    return result


def pair(value: Any) -> tuple[float, float]:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("each coordinate must be a two-element array")
    return finite_number(value[0]), finite_number(value[1])


def analyze(payload: dict[str, Any]) -> dict[str, Any]:
    """Measure point radii relative to a supplied center, not a fitted circle."""
    if not isinstance(payload, dict):
        raise ValueError("input must be a JSON object")
    cx, cy = pair(payload.get("center"))
    radius = finite_number(payload.get("radius"))
    width = finite_number(payload.get("half_width"))
    if radius <= 0 or width < 0 or width > radius:
        raise ValueError("require radius > 0 and 0 <= half_width <= radius")
    lower, upper = radius - width, radius + width
    source = payload.get("points")
    if not isinstance(source, list) or not 1 <= len(source) <= 10000:
        raise ValueError("points must contain between 1 and 10000 entries")
    rows = []
    for index, raw in enumerate(source, start=1):
        x, y = pair(raw)
        r = math.hypot(x - cx, y - cy)
        status = "inside-inner" if r < lower else "outside-outer" if r > upper else "within-band"
        rows.append({"index": index, "x": x, "y": y, "distance": r,
                     "radial_offset": r - radius, "status": status})
    count = sum(row["status"] == "within-band" for row in rows)
    return {"center": [cx, cy], "radius": radius, "half_width": width,
            "lower": lower, "upper": upper, "points": rows,
            "within_band_count": count, "point_count": len(rows)}


def render_svg(result: dict[str, Any]) -> str:
    cx, cy = result["center"]
    upper = result["upper"]
    if result["points"]:
        span = max(upper, *(max(abs(p["x"] - cx), abs(p["y"] - cy)) for p in result["points"]))
    else:
        span = upper
    # Center-relative map with +Y displayed upward.
    screen = lambda x, y: (250 + (x - cx) / span * 200, 250 - (y - cy) / span * 200)
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="500" viewBox="0 0 720 500">',
             '<rect width="720" height="500" fill="#f8fafc"/>',
             '<g font-family="Arial,sans-serif" font-size="13" fill="#172033">',
             '<text x="20" y="25" font-size="18" font-weight="bold">Radial boundary demo</text>',
             '<text x="20" y="44">Synthetic points • mathematical illustration only</text>']
    def circle(r: float, attrs: str) -> str:
        return f'<circle cx="250" cy="250" r="{r / span * 200:.6g}" {attrs}/>'
    lines += [circle(upper, 'fill="#e0f2fe" stroke="#0369a1" stroke-width="1.5"'),
              circle(result["lower"], 'fill="#f8fafc" stroke="#0369a1" stroke-width="1.5"'),
              circle(result["radius"], 'fill="none" stroke="#64748b" stroke-dasharray="5 5"'),
              '<path d="M35 250H465 M250 35V465" stroke="#94a3b8" stroke-width="1"/>',
              '<text x="462" y="244">+X</text><text x="256" y="63">+Y</text>',
              '<circle cx="250" cy="250" r="3" fill="#0f172a"/>']
    colors = {"within-band": "#15803d", "inside-inner": "#b45309", "outside-outer": "#b91c1c"}
    for p in result["points"]:
        sx, sy = screen(p["x"], p["y"])
        label = html.escape(f'P{p["index"]}: r={p["distance"]:.6g}; {p["status"]}')
        color = colors[p["status"]]
        lines += [f'<circle cx="{sx:.6g}" cy="{sy:.6g}" r="4" fill="{color}" stroke="white"><title>{label}</title></circle>']
    lines += ['<rect x="485" y="65" width="220" height="237" rx="8" fill="white" stroke="#cbd5e1"/>',
              '<text x="500" y="87" font-weight="bold">Illustrative geometry</text>']
    for i, label in enumerate([f'Nominal radius: {result["radius"]:.6g}',
                               f'Inner boundary: {result["lower"]:.6g}',
                               f'Outer boundary: {result["upper"]:.6g}',
                               f'Within band: {result["within_band_count"]}/{result["point_count"]}']):
        lines += [f'<text x="500" y="{111 + 22*i}">{html.escape(label)}</text>']
    for i, (key, label) in enumerate([("within-band", "Within band"), ("inside-inner", "Inside inner boundary"), ("outside-outer", "Outside outer boundary")]):
        y = 205 + i * 24
        lines += [f'<circle cx="505" cy="{y-4}" r="4" fill="{colors[key]}"/>',
                  f'<text x="516" y="{y}">{label}</text>']
    lines += ['<text x="20" y="480">Fixed input center • uniform radial band • no physical measurement claims</text>',
              '</g></svg>']
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON describing synthetic points")
    parser.add_argument("--svg", required=True, type=Path, help="new SVG output path")
    parser.add_argument("--report", required=True, type=Path, help="new JSON output path")
    args = parser.parse_args()
    try:
        paths = [x.resolve() for x in (args.input, args.svg, args.report)]
        if len(set(paths)) != 3 or args.svg.exists() or args.report.exists():
            raise ValueError("input and outputs must be distinct; outputs must not exist")
        result = analyze(json.loads(args.input.read_text(encoding="utf-8")))
        svg = render_svg(result)
        with args.svg.open("x", encoding="utf-8") as f:
            f.write(svg)
        try:
            with args.report.open("x", encoding="utf-8") as f:
                f.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
        except OSError:
            args.svg.unlink()
            raise
    except (ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    print(f"{result['within_band_count']}/{result['point_count']} points within mathematical band")


if __name__ == "__main__":
    main()
