# Original paradigm figure crops

The homepage displays three CSS crop windows into the **unchanged original** `assets/motivation.webp` (2400 × 2264). No diagram text, shapes, or connections are redrawn. All three panels use the same display scale, with column widths proportional to the original crop widths.

| Panel | Left | Top | Width | Height |
| --- | ---: | ---: | ---: | ---: |
| Kinematic VLA | 60 | 0 | 1000 | 1040 |
| Arm-centric force-aware VLA | 1105 | 0 | 1120 | 1040 |
| FWBC-VLA | 80 | 1090 | 2020 | 1110 |

Coordinates are source-image pixels. The crops exclude shared divider lines and outside whitespace; each panel keeps its original internal layout and labels. The FWBC-VLA crop ends at x = 2100 to exclude the vertical right-side caption, as requested.

Original image SHA-256: `a09c8be28646f4401fb613430daf7c3ea49802a8b11dd2c4c449333cf233773e`.

The native SVG redraws and their generator were removed at the user's request. The `200 Hz` dataset label is a text overlay at the existing bracket; `assets/dataset.webp` remains unchanged.

## Framework terminology correction

`assets/framework.svg` embeds the unchanged original `framework.webp` and replaces only the lower panel title with **Force-Aware Base Compensation**, matching the compensation terminology in Sec. 4.4 and the framework caption. A native SVG text overlay covers the previous title; all module geometry and arrows remain intact. The homepage image, interaction title, and projected-load connection title use the corrected terminology.
