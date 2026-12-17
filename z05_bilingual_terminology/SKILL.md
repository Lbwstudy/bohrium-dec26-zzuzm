---
name: bilingual-terminology-skill
description: Build verified EN-ZH domain terminology bases (terminology.csv, terminology.json) with source evidence and Harbor result.json.
---
# 专业领域中英术语库建设
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/build_terms.py --spec <spec.json> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
