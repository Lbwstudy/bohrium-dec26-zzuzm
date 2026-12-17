---
name: z07-multidoc-compare
description: Align multiple papers onto a 7-facet comparison matrix with per-cell provenance and metric/unit comparability flags.
---

# 多篇论文的对照与整合 (`challenge-95061011`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Every cell in the comparison matrix must trace back to its exact source paper; flag unit/dataset mismatches explicitly.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/compare_papers.py --input-dir /input --out /app/output/result.json
```
1. Extract all 7 facets (`target_object`, `dataset`, `method`, `conditions`, `metrics`, `conclusions`, `limitations`) per paper.
2. Flag metric/unit comparability mismatches.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Missing facet in a paper: record `not_reported`, never infer.
