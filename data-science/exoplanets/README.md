# How we found other worlds — Data in Motion #1

A reproducible data-science and animation project. Each dot represents **one cataloged confirmed exoplanet**, colored by its first discovery method and introduced in discovery-year order. This is an original AI-assisted educational visualization, not a claim of independent programming proficiency.

![Animated dot chart showing catalog counts from 1992 to 2026](preview.gif)

## Finding

The NASA Exoplanet Archive snapshot, accessed January 2, 2027 UTC, contains 6,488 distinct planets across 35 discovery years (1992–2026, counting years without discoveries). In this snapshot 4,803 (74.03%) were originally identified by transit, 1,207 by radial velocity, 296 by microlensing, 99 by imaging and 83 by all seven remaining methods combined. The 2016 cohort contains 1,503 planets. These are catalog counts, not a census of planets that exist.

| Discovery year through | Cumulative catalog planets | Transit discoveries |
|---|---:|---:|
| 1992 | 2 | 0 |
| 1995 | 4 | 0 |
| 2008 | 318 | 42 |
| 2014 | 1,783 | 1,169 |
| 2016 | 3,441 | 2,699 |
| 2026 | 6,488 | 4,803 |

The archive defines discovery year and method as the year and method of first identification. Some planets are later detected using other methods; the same planet is counted only once here. Planets detected by a method are not necessarily planets first discovered by that method. The count history is reconstructed from the current catalog rather than archived count snapshots from each prior year. Selection effects (e.g., viewing geometry, survey targets, sensitivity), data revisions and confirmation criteria matter. The chart does not infer the true underlying planet population or method effectiveness. Dot positions encode order only, not astronomy coordinates or planet properties. Timing is edited for a short video; year labels, counts and category colors are discrete observations, not interpolated measurements.

## How to run

Use Python 3.10+; for animation only, install [Pillow](https://pillow.readthedocs.io/) and [ffmpeg](https://ffmpeg.org/) on your own machine. No API key, paid services, or personal data.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python animate.py --stills --output data-in-motion-exoplanets.mp4
```

The included `discoveries_by_year_method.csv` is the **pinned derived aggregate**, 142 year/method groups. The animation is designed for this specific snapshot and is not a generic rescaling tool. The animation regenerates the 24-second, 1080×1920 portrait visualization (24fps encoded, 12fps held motion), without the optional private narration or mascot. The GIF is a smaller silent preview.

To independently refresh and audit the live source, run:

```sh
python analysis.py --download --output refreshed_counts.csv
```

This downloads two temporary CSVs from the Archive TAP service: one row per planet, and separately the server's count per year and method. The script rejects duplicate names, incomplete records, unexpected schema, and disagreement between the two queries. The raw files are not redistributed here. The service updates, so a newer response may legitimately differ from the pinned aggregate; do not overwrite the pinned file or run the snapshot-specific animation with refreshed data without reviewing it.

## Data dictionary

| Field | Type | Meaning |
|---|---|---|
| disc_year | integer year | Year of discovery assigned by archive |
| discoverymethod | string | Method of first identification, from archive |
| planets | integer count | Number of unique catalog rows for that pair |

Source retrieval: two HTTP 200 responses on Jan 2, 2027 UTC (approximately 02:35–02:36 UTC). All 6,488 names were unique. All 142 groups matched the independent server aggregation. Seven unit tests passed with the actual source files present; the source-dependent test skips when only the aggregate is present. Source integrity:

- Raw source SHA-256: `8d56cd90c55a4118fe47cd89915c7326f1c36b7afbc9a7558d9ad517a200c0a7`
- Independent aggregate response SHA-256: `f5779a39b4d491f9d0cebd50c34319d8117a3bb20ac0df8371cccf9dd68c76f8`
- Pinned derived CSV SHA-256: `86735192312e915249dd3c1b8825d41538f019da79e6fd82ca3adab2d8c4f644`

## Sources and attribution

Data from the NASA Exoplanet Archive. Caltech operates the archive on behalf of NASA's Exoplanet Exploration Program. The visualization, code, and derived counts are original educational work; source data remain subject to their source terms, not the repository code license.

- [Planetary Systems Composite Parameters (PSCompPars)](https://doi.org/10.26133/NEA13)
- [Christiansen et al. (2025), NASA Exoplanet Archive and Exoplanet Follow-up Observing Program](https://doi.org/10.3847/PSJ/ade3c2)
- [Data column definitions](https://exoplanetarchive.ipac.caltech.edu/docs/API_TD_columns.html)
- [TAP query guide](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html)
- [Acknowledgment guidance](https://exoplanetarchive.ipac.caltech.edu/docs/acknowledge.html)

## Learn from this project

1. Why does the row-per-planet table avoid duplicate counts when grouping?
2. Recompute the missing year between 1992 and 1994: what should a cumulative count do?
3. Calculate the radial-velocity proportion with the same denominator and round at display time only.
4. Write a test that guards against a missing method category in a newly downloaded source.
