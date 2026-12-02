# Paradigm comparison

These three native SVG schematics re-layout the existing manuscript's Introduction figure, “Comparison of VLA loco-manipulation paradigms” (`paper/main.tex`, label `fig:paradigms`; original website image `assets/motivation.webp`).

- Kinematic VLA: nominal task actions reach whole-body control without explicit interaction feedback.
- Arm-centric force-aware VLA: contact feedback informs task adaptation, without a dedicated body-compensation branch.
- FWBC-VLA: sensorless interaction estimation provides force tokens and projected load for the task and body-compensation pathways.

The robot glyph is a schematic, and the diagrams introduce no new evaluation results. Rebuild using `python3 homepage/tools/generate_paradigm_diagrams.py` from the project root.
