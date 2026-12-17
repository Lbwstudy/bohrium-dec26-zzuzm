---
name: multistep-data-analysis-skill
description: Execute declarative multi-step data analysis DAGs with per-step checkpoints, SHA-256 provenance, and reconciled final tables and reports.
---
# Multi-Step Data Analysis Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/run_pipeline.py --dag <dag.json> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
