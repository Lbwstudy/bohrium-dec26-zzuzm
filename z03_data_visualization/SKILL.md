---
name: sci-data-visualization-skill
description: Generate publication-grade Okabe-Ito colorblind-safe charts with overlaid raw points, explicit sample sizes, editable SVG text, PDF, and 300 DPI PNG.
---
# Scientific Data Visualization Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/plot_data.py --input-csv <csv> --spec <spec.json> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
