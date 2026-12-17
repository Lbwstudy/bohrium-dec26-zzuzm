# 多步骤数据分析 Agent 技能包

## 好任务
解决多表关联、筛选、聚合等长链路分析中中间态丢失与前后数字不一致的问题。

## 好作品
声明式 DAG 流水线，每步保存检查点与输入 SHA-256 溯源，输出 `final_table.csv`、`pipeline_trace.json` 与 `analysis_report.md`。

## 好效果
已在 3 步（load → filter → aggregate）合成流水线上实测通过，检查点与最终结果完全对账。
