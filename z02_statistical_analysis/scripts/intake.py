#!/usr/bin/env python3
"""Phase 1 Intake: Inspect /input/case.json, task.md, data dictionaries, and tabular/JSON files (sci-statistical-analysis-skill)."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

MISSING_TOKENS = {"", "na", "n/a", "nan", "null", "none", "nd", "n.d.", "<lod", "-999", "-9999", "."}


def extract_contract(case_data: dict[str, Any]) -> list[str]:
    oc = case_data.get("output_contract")
    if isinstance(oc, dict):
        if isinstance(oc.get("required_fields"), list):
            return [str(x) for x in oc["required_fields"]]
        for k in ("fields", "properties"):
            if isinstance(oc.get(k), dict):
                return list(oc[k].keys())
        return [str(k) for k in oc.keys()]
    if isinstance(oc, list):
        return [str(x) for x in oc]
    return []


def inspect_csv(path: Path) -> dict[str, Any]:
    for enc in ("utf-8-sig", "utf-8", "gbk", "gb18030"):
        try:
            with path.open("r", encoding=enc, newline="") as f:
                rows = list(csv.DictReader(f))
            cols = list(rows[0].keys()) if rows else []
            miss_counts = {c: sum(1 for r in rows if str(r.get(c, "")).strip().lower() in MISSING_TOKENS) for c in cols}
            return {"path": str(path), "encoding": enc, "columns": cols, "row_count": len(rows), "missing_counts": miss_counts, "sample_rows": rows[:6]}
        except UnicodeDecodeError:
            continue
    return {"path": str(path), "error": "encoding_failed"}


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase 1 intake.")
    ap.add_argument("--case-json", default="/input/case.json")
    ap.add_argument("--input-dir")
    ap.add_argument("--out", default="/app/work/intake.json")
    args = ap.parse_args()

    cp = Path(args.case_json)
    case_data = json.loads(cp.read_text(encoding="utf-8-sig")) if cp.is_file() else {}
    in_dir = Path(args.input_dir) if args.input_dir else (cp.parent if cp.is_file() else Path("/input"))

    tables, texts = [], []
    if in_dir.is_dir():
        for p in sorted(in_dir.rglob("*")):
            if not p.is_file() or p.name in ("case.json", "task.md"):
                continue
            ext = p.suffix.lower()
            if ext in (".csv", ".tsv"):
                tables.append(inspect_csv(p))
            elif ext in (".md", ".txt", ".json"):
                texts.append({"path": str(p), "excerpt": p.read_text(encoding="utf-8", errors="replace")[:8000]})

    rep = {
        "ok": True,
        "skill": "sci-statistical-analysis-skill",
        "case_id": case_data.get("case_id") or case_data.get("id") or "unknown_case",
        "required_output_fields": extract_contract(case_data),
        "tables": tables,
        "texts": texts,
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "case_id": rep["case_id"], "tables": len(tables), "texts": len(texts)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
