---
name: z08-patent-tech-search
description: Normalize patent numbers, link observed family records, and preserve legal-status and OCR boundaries.
---

# 专利与技术文献检索 (`challenge-ad3e9357`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Finite patent corpus only: `current_official_legal_status` is `unknown` unless official register is provided; observed links are not exhaustive families.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/patent_search_audit.py --input-dir /input --out /app/output/result.json
```
1. Normalize patent publication/application numbers.
2. Record observed family links and retain WO/OCR boundaries.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Missing official legal register: explicitly set `current_official_legal_status: unknown`.
