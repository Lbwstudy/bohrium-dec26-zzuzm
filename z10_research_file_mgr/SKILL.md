---
name: z10-research-file-mgr
description: SHA-256 content-hash deduplication, version tracking, and structured research library archiving.
---

# 科研资料入库、版本管理与归档 Skill (`challenge-2bfd9194`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Operate on the actual provided file library; never invent private Zotero accounts or missing PDFs.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/manage_library.py --input-dir /input --out-dir /app/output
```
1. Hash every file with SHA-256 to separate exact duplicates from distinct versions.
2. Emit `inventory.json`, `dedup_report.json`, and `result.json`.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Corrupted or unreadable file: log error in `operation_log` without silent skipping.
