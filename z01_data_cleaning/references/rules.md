# 科研数据清洗与处理 (`challenge-a0e888fa`) — Domain Rules & Reference Tables

## Core Grounding
Published aggregate table transcriptions with injected storage/encoding faults, dictionary, per-metric unit/QC rules, and workorder. NEVER silently impute missing/invalid source values or infer/fabricate population statistics.

## Reference Matrix
| Token | Classification | Output Value |
|---|---|---|
| `NA`, `-999`, `<LOD` | Missing sentinel | `""` (null, counted) |
| `0`, `0.0` | True zero | Preserved as `0` |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
