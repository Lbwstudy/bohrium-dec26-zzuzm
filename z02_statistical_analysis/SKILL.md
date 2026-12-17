---
name: z02-statistical-analysis
description: 统计分析与结果解读 (challenge-c0e1e220) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 统计分析与结果解读 (`challenge-c0e1e220`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Complete attributed UCI Concrete(1030), Iris(150), Wine(178) snapshots and actual SQLite databases (plus general CSV/SQLite tables). Never hard-compute on `n < 3` or zero-variance groups.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/run_stats.py --input-dir /input --out /app/output/result.json
```
1. Compute per-column descriptives (`n`, `missing`, `mean`, `sd`, `median`, `q1`, `q3`, `iqr`, `min`, `max`, `skewness`).
2. Auto-run group comparisons (Welch t-test + Mann-Whitney U with Cohen's d & 95% CI for 2 groups; one-way ANOVA + Kruskal-Wallis with eta² for 3+ groups) and pairwise Pearson/Spearman correlations.
3. Apply Benjamini-Hochberg FDR adjustment across all tests.
**Important**: After running `run_stats.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- `n < 3` or `zero_variance`: emit explicit guard status instead of `NaN`.
- Non-normal/skewed data: report non-parametric alongside parametric.
