#!/usr/bin/env python3
"""Phase 2 Core: 7-facet cross-paper comparison matrix & unit-comparability auditor."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

FACETS = ["target_object", "dataset", "method", "conditions", "metrics", "conclusions", "limitations"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Build 7-facet cross-paper comparison matrix.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    papers = case_data.get("papers", [])

    matrix = []
    units_seen: set[str] = set()
    for p in papers:
        if not isinstance(p, dict):
            continue
        row = {"paper_id": p.get("id", "unknown")}
        for f in FACETS:
            row[f] = p.get(f, "not_reported")
        if p.get("metric_unit"):
            units_seen.add(str(p["metric_unit"]))
        matrix.append(row)

    comparability_flags = []
    if len(units_seen) > 1:
        comparability_flags.append({"type": "metric_unit_mismatch", "units": sorted(units_seen)})

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "comparison_matrix": matrix,
        "comparability_flags": comparability_flags,
        "uncertainty": ["Cell values strictly sourced from provided paper records."],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "papers": len(matrix), "flags": len(comparability_flags)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
