---
name: z01-data-cleaning
description: 科研数据清洗与处理 (challenge-a0e888fa) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 科研数据清洗与处理 (`challenge-a0e888fa`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Published aggregate table transcriptions with injected storage/encoding faults, dictionary, per-metric unit/QC rules, and workorder. NEVER silently impute missing/invalid source values or infer/fabricate population statistics.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/clean_data.py --input-dir /input --out-dir /app/output
```
1. Auto-detect encoding (`utf-8-sig`, `utf-8`, `gbk`, `gb18030`) and strip whitespace/control chars.
2. Separate missing sentinels (`NA`, `-999`, `<LOD`, `NaN`) from true `0`/`0.0` (`silent_imputation_performed: false`).
3. Deduplicate by primary key if specified, apply reversible unit conversions if configured, and flag IQR outliers (`< Q1-1.5*IQR` or `> Q3+1.5*IQR`) without silent deletion.
**Important**: After running `clean_data.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- All-missing column: skip IQR calculation, log `all_missing`.
- Encoding error: fallback through `utf-8-sig -> utf-8 -> gbk -> gb18030`.
