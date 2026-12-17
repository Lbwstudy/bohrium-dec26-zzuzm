---
name: z06-lit-data-standardize
description: Clean literature-extracted records with decimal-comma normalization, reversible unit conversion, condition-aware deduplication, and provenance logs.
---

# 文献数据清洗与标准化 (`challenge-f4bca185`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: NEVER merge records from different experimental conditions (`condition_context`). Preserve missing values as null; log unknown units in `pending_human_confirmation`.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/standardize_lit_data.py --input-dir /input --out /app/output/result.json
```
1. Normalize locale numbers (`1,25` -> `1.25`) and reversible units (`mV -> V`, `mg/L -> g/L`, `C -> K`).
2. Deduplicate ONLY within identical `(paper_id, condition_context, metric)`.
3. Emit full `change_log` and `pending_human_confirmation`.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Unknown unit or scientific conflict: flag in `pending_human_confirmation` instead of guessing.
