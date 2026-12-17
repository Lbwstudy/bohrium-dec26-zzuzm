---
name: sci-statistical-analysis-skill
description: Run assumption-first statistical hypothesis testing (Shapiro-Wilk, Levene, t-test/Welch/Mann-Whitney/ANOVA/Kruskal-Wallis), effect sizes, BH-FDR correction, and reconciled reports.
---
# Statistical Analysis Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/run_stats.py --input-csv <csv> --plan <plan.json> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
