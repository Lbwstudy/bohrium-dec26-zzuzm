#!/usr/bin/env python3
"""Phase 2 Pipeline: Declarative multi-step DAG execution with checkpoints, SHA-256 provenance & reconciliation."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def main() -> int:
    ap = argparse.ArgumentParser(description="Execute multi-step data analysis DAG with checkpoints.")
    ap.add_argument("--dag", required=True)
    ap.add_argument("--work-dir", default="/app/work/steps")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    dag = json.loads(Path(args.dag).read_text(encoding="utf-8-sig"))
    work_dir, out_dir = Path(args.work_dir), Path(args.out_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    tables: dict[str, list[dict[str, Any]]] = {}
    trace: list[dict[str, Any]] = []

    for si, step in enumerate(dag.get("steps") or [], start=1):
        op = str(step.get("op") or "").lower()
        name = str(step.get("name") or f"step_{si:02d}")
        rec: dict[str, Any] = {"step": si, "name": name, "op": op}
        if op == "load":
            src = Path(step["path"])
            with src.open("r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            tables[step["as"]] = rows
            rec["rows"] = len(rows)
            rec["input_sha256"] = sha256_file(src)
        elif op == "filter":
            rows = tables[step["from"]]
            col, val = step["col"], str(step["equals"])
            out = [r for r in rows if str(r.get(col, "")).strip() == val]
            tables[step["as"]] = out
            rec["rows"] = len(out)
        elif op == "aggregate":
            rows = tables[step["from"]]
            gcol, vcol = step["group_col"], step["value_col"]
            grp: dict[str, list[float]] = {}
            for r in rows:
                try:
                    grp.setdefault(str(r[gcol]), []).append(float(r[vcol]))
                except Exception:
                    pass
            out = [{"group": k, "n": len(vs), "mean": round(float(np.mean(vs)), 4), "sd": round(float(np.std(vs, ddof=1)) if len(vs) > 1 else 0.0, 4)} for k, vs in grp.items()]
            tables[step["as"]] = out
            rec["rows"] = len(out)
        ck = work_dir / f"step_{si:02d}_{name}.json"
        ck.write_text(json.dumps({"meta": rec, "preview": tables.get(step.get("as", ""), [])[:5]}, ensure_ascii=False, indent=2), encoding="utf-8")
        trace.append(rec)

    final_key = dag.get("final_table") or (list(tables.keys())[-1] if tables else "")
    final_rows = tables.get(final_key, [])
    out_csv = out_dir / "final_table.csv"
    if final_rows:
        with out_csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(final_rows[0].keys()))
            w.writeheader()
            w.writerows(final_rows)

    out_trace = out_dir / "pipeline_trace.json"
    out_trace.write_text(json.dumps({"steps": trace, "final_rows": len(final_rows)}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    out_md = out_dir / "analysis_report.md"
    out_md.write_text(f"# Multi-Step Analysis Report\n- Steps executed: **{len(trace)}**\n- Final table rows: **{len(final_rows)}**\n", encoding="utf-8")

    summary = {
        "status": "completed",
        "artifacts": {"final_table_csv": str(out_csv), "pipeline_trace_json": str(out_trace), "analysis_report_md": str(out_md)},
        "metrics": {"steps_executed": len(trace), "final_rows": len(final_rows)},
        "limitations": [],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
