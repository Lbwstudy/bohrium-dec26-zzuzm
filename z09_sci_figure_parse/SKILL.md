---
name: z09-sci-figure-parse
description: Parse provided scientific figure images and original tables while explicitly reporting unprovided figure pixel gaps.
---

# 阅读02｜科研图表解析 (`challenge-f35e4ca5`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Organizer Revision v2: parse the provided image(s) and ALL original tables; list unprovided figure captions as `missing_pixel_gaps` without fabricating.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/parse_figure.py --input-dir /input --out /app/output/result.json
```
1. Inspect image dimensions/mode via PIL and parse all CSV/JSON tables.
2. Record missing figure pixels in `missing_pixel_gaps`.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Unprovided figure image: list in `missing_pixel_gaps`, never fabricate values.
