---
name: z04-multistep-analysis-agent
description: 科研多步骤数据分析 Skill (agent-6aefb2fd) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 科研多步骤数据分析 Skill (`agent-6aefb2fd`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Execute all 5 real stages (`ingest -> clean -> analyze -> visualize -> report`) in one environment with per-stage SHA-256 checkpoints and reproducible artifacts.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/run_pipeline.py --input-dir /input --out-dir /app/output
```
1. `ingest`: Load CSV/TSV/SQLite/JSON and record raw schema & SHA-256.
2. `clean`: Normalize sentinels without silent imputation, write `cleaned_data.csv`.
3. `analyze`: Compute real descriptives & correlations, write `stats_summary.json`.
4. `visualize`: Generate data-driven PNG + SVG chart.
5. `report`: Write `analysis_report.md` summarizing actual numbers and checkpoint hashes.
**Important**: After running `run_pipeline.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Empty table or missing numeric columns: complete stages gracefully with explicit `skipped_reason`.
