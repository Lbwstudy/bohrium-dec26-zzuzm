---
name: z03-data-visualization
description: 科研数据可视化 (challenge-9562cc8d) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 科研数据可视化 (`challenge-9562cc8d`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Generate actual publication-grade PNG (300 DPI) + editable SVG charts from real CSV/SQLite data — never text-only suggestions.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/plot_data.py --input-dir /input --out-dir /app/output
```
1. Inspect numeric and categorical columns from CSV/SQLite.
2. Plot actual data (grouped bar with 95% CI / scatter + OLS trendline / histogram) using Okabe-Ito colorblind-safe palette (`#0072B2`, `#D55E00`, `#009E73`, `#CC79A7`, `#E69F00`).
3. Export both PNG and editable SVG, and write `plot_audit.json` reconciling plotted values against source data (`max_abs_diff == 0.0`).
**Important**: After running `plot_data.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Matplotlib unavailable: fall back to data-driven SVG generation.
- Too many categories: aggregate top categories and note in caption.
