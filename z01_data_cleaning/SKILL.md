---
name: sci-data-cleaning-skill
description: Clean messy scientific tables with missing-sentinel vs true-zero distinction, normalized deduplication, reversible unit conversion, outlier flagging, and reconciled data quality reports.
---
# Scientific Data Cleaning Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/clean_data.py --input-csv <csv> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
