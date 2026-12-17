# 科研多步骤数据分析 Skill (`agent-6aefb2fd`) — Domain Rules & Reference Tables

## Core Grounding
Execute all 5 real stages (`ingest -> clean -> analyze -> visualize -> report`) in one environment with per-stage SHA-256 checkpoints and reproducible artifacts.

## Reference Matrix
| Stage | Artifact |
|---|---|
| 1. ingest | `stage_1_ingest.json` |
| 2. clean | `cleaned_data.csv` |
| 3. analyze | `stats_summary.json` |
| 4. visualize | `figure_1.png` / `.svg` |
| 5. report | `analysis_report.md` |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
