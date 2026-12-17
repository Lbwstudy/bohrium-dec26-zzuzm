# 统计分析与结果解读 (`challenge-c0e1e220`) — Domain Rules & Reference Tables

## Core Grounding
Complete attributed UCI Concrete(1030), Iris(150), Wine(178) snapshots and actual SQLite databases (plus general CSV/SQLite tables). Never hard-compute on `n < 3` or zero-variance groups.

## Reference Matrix
| Design | Primary Test | Non-Parametric | Effect Size |
|---|---|---|---|
| 2 groups | Welch t-test | Mann-Whitney U | Cohen's d |
| 3+ groups | One-way ANOVA | Kruskal-Wallis | eta² |
| 2 numeric | Pearson r | Spearman rho | R² |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
