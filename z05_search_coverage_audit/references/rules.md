# 检索覆盖率与遗漏分析 (`challenge-0467f5db`) — Domain Rules & Reference Tables

## Core Grounding
Finite reference-set comparison only; NEVER fabricate hits or claim live remote recall.

## Reference Matrix
| Miss Category | Meaning |
|---|---|
| `query_term_gap` | Missing synonym/keyword |
| `database_coverage_gap` | Source did not index paper |
| `date_or_filter_exclusion` | Excluded by year/type filter |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
