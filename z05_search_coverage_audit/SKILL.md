---
name: z05-search-coverage-audit
description: 检索覆盖率与遗漏分析 (challenge-0467f5db) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 检索覆盖率与遗漏分析 (`challenge-0467f5db`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Finite reference-set comparison only; NEVER fabricate hits or claim live remote recall.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/audit_coverage.py --input-dir /input --out /app/output/result.json
```
1. Align `reference_set` against `retrieved_hits` via normalized DOI/PMID/title keys.
2. Compute exact `recall = matched_count / len(reference_set)`.
3. Classify every missed paper into `query_term_gap`, `database_coverage_gap`, `date_or_filter_exclusion`, `metadata_or_id_mismatch`, or `retracted_or_duplicate`, and generate targeted supplemental queries.
**Important**: After running `audit_coverage.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Empty reference set: return `recall: 0.0` with explicit note.
- Retracted/duplicate reference: classify as `retracted_or_duplicate`.
