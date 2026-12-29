# Radial Boundary Geometry Lab
An independently recreated, AI-assisted educational demonstration inspired by a general interest in geometric metrology. It uses only invented coordinates and original standalone code. It does not contain employer files or reproduce a prior workplace implementation. It is not a commercial inspection system, standards implementation, or claim of independent authorship.

## Run it
Requires Python 3.10+; no external Python packages.
```sh
python radial_demo.py sample.json --svg demo.svg --report demo.json
python -m unittest -v
```
The CLI creates two new files; it refuses to overwrite existing files. Open the SVG in a browser to explore the diagram. Hover over colored markers to see each numerical radius and band classification.

## The math
For a supplied center (cx, cy) and point (x, y), compute Euclidean distance:
`d = sqrt((x - cx)^2 + (y - cy)^2)`.
Let nominal radius be R and radial half-width be h. The band is the closed interval
`[R-h, R+h]`. A point is within the mathematical band when its computed distance falls inside that interval, including either endpoint. The signed radial offset is `d-R`. The sample uses R=5 and h=0.5 in arbitrary synthetic units. The points at radii 4.5 and 5.5 are exactly at the two boundaries, while radius 6 and radius sqrt(8) are outside. The expected count is 5/7. The SVG uses a common scale on both axes, not a stretched view.

## Input schema
JSON object containing center (two numeric components), radius (positive), half_width (nonnegative and no greater than radius), and points (array of 1–10,000 two-component coordinates). Finite inputs of magnitude at most 1e9 are accepted. Coordinates are assumed to share the same arbitrary unit.

## Limitations
No circle fitting, measurement uncertainty, physical instrument, datum construction, 3D surface evaluation, standardized geometric interpretation, calibration, acceptance decision or certification is provided. No numerical epsilon is applied at the boundary: binary floating-point approximation can affect borderline distances. The finite synthetic samples are not evidence for an entire continuous surface. Displayed labels round the computed values for legibility; numerical classification is based on the unrounded computed distances.

## Validation
The seven standard-library tests cover inclusivity, translated center, distances and offsets, zero width, validation failures, SVG parsing, tiny-radius handling, and CLI output/overwrite behavior. This is a mathematical test suite only, not evidence of metrology-system accuracy.
