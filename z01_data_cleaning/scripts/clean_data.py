#!/usr/bin/env python3
"""Phase 2 Clean: Missing-sentinel distinction, normalized deduplication, unit conversion, outlier audit & reconciled report."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np

ND_TOKENS = {"nd", "n.d.", "<lod", "bdl", "below_lod", "未检出", "未检测"}
MISS_TOKENS = {"", "na", "n/a", "nan", "null", "none", "-999", "-9999", "."}


def conv_unit(val: float, u_from: str, u_to: str) -> tuple[float, bool]:
    f = (u_from or "").strip().lower().replace("μ", "u")
    t = (u_to or "").strip().lower().replace("μ", "u")
    if f == t or not f or not t:
        return val, False
    factors = {
        ("mg/l", "ug/ml"): 1.0, ("ug/ml", "mg/l"): 1.0,
        ("g/l", "mg/l"): 1000.0, ("mg/l", "g/l"): 0.001,
        ("g", "mg"): 1000.0, ("mg", "g"): 0.001,
        ("mg", "ug"): 1000.0, ("ug", "mg"): 0.001,
    }
    if (f, t) in factors:
        return val * factors[(f, t)], True
    return val, False


def main() -> int:
    ap = argparse.ArgumentParser(description="Clean scientific tabular data with full auditability.")
    ap.add_argument("--input-csv", required=True)
    ap.add_argument("--rules", help="Optional cleaning_rules.json")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rules = json.loads(Path(args.rules).read_text(encoding="utf-8-sig")) if args.rules and Path(args.rules).is_file() else {}

    with Path(args.input_csv).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0].keys()) if rows else []

    pk_cols = list(rules.get("primary_key") or ([cols[0]] if cols else []))
    num_cols = list(rules.get("numeric_cols") or [])
    unit_col = rules.get("unit_col")
    target_unit = rules.get("target_unit", "")
    bounds = rules.get("physical_bounds") or {}

    # 1. Normalized deduplication
    seen_keys: dict[str, int] = {}
    dedup_rows: list[dict[str, Any]] = []
    dup_groups: list[dict[str, Any]] = []
    for idx, r in enumerate(rows):
        norm_k = "|".join(re.sub(r"\s+", "", str(r.get(k, "")).strip().lower()) for k in pk_cols)
        if norm_k in seen_keys:
            dup_groups.append({"key": norm_k, "kept_row": seen_keys[norm_k], "dropped_row": idx})
            continue
        seen_keys[norm_k] = idx
        dedup_rows.append(dict(r))

    # 2. Missing-sentinel vs true-zero & unit conversion
    missing_summary: dict[str, dict[str, int]] = {}
    unit_conversions = 0
    for c in num_cols:
        missing_summary[c] = {"true_zero": 0, "nd_below_lod": 0, "missing": 0, "valid_nonzero": 0}
        status_col = f"{c}_status"
        for r in dedup_rows:
            raw_s = str(r.get(c, "")).strip()
            low = raw_s.lower()
            if low in ND_TOKENS:
                r[c] = ""
                r[status_col] = "ND_below_LOD"
                missing_summary[c]["nd_below_lod"] += 1
            elif low in MISS_TOKENS:
                r[c] = ""
                r[status_col] = "missing"
                missing_summary[c]["missing"] += 1
            else:
                try:
                    v = float(raw_s)
                    if unit_col and target_unit and r.get(unit_col):
                        v, changed = conv_unit(v, str(r[unit_col]), target_unit)
                        if changed:
                            r["original_unit"] = r[unit_col]
                            r[unit_col] = target_unit
                            unit_conversions += 1
                    r[c] = round(v, 6)
                    if v == 0.0:
                        r[status_col] = "true_zero"
                        missing_summary[c]["true_zero"] += 1
                    else:
                        r[status_col] = "valid"
                        missing_summary[c]["valid_nonzero"] += 1
                except ValueError:
                    r[status_col] = "parse_error"
                    missing_summary[c]["missing"] += 1

    # 3. Outlier flagging (IQR + physical bounds)
    outlier_records: list[dict[str, Any]] = []
    for c in num_cols:
        vals = [float(r[c]) for r in dedup_rows if isinstance(r.get(c), (int, float)) and math.isfinite(float(r[c]))]
        if len(vals) >= 4:
            q1, q3 = float(np.percentile(vals, 25)), float(np.percentile(vals, 75))
            iqr = q3 - q1
            lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        else:
            lo, hi = -1e18, 1e18
        if c in bounds:
            lo = max(lo, float(bounds[c].get("min", lo)))
            hi = min(hi, float(bounds[c].get("max", hi)))
        for ri, r in enumerate(dedup_rows):
            v = r.get(c)
            if isinstance(v, (int, float)) and (v < lo or v > hi):
                r[f"{c}_outlier"] = "flagged"
                outlier_records.append({"row": ri, "column": c, "value": v, "bounds": [round(lo, 4), round(hi, 4)], "action": "flagged_retained"})

    out_cols = list(dict.fromkeys(k for r in dedup_rows for k in r.keys())) if dedup_rows else cols
    out_csv = out_dir / "cleaned_data.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out_cols)
        w.writeheader()
        w.writerows(dedup_rows)

    log_payload = {
        "raw_rows": len(rows), "cleaned_rows": len(dedup_rows),
        "duplicates_removed": len(dup_groups), "duplicate_groups": dup_groups,
        "unit_conversions": unit_conversions, "missing_summary": missing_summary,
        "outliers_flagged": len(outlier_records), "outlier_records": outlier_records,
    }
    out_log = out_dir / "cleaning_log.json"
    out_log.write_text(json.dumps(log_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = [
        "# Data Quality & Cleaning Report",
        f"- Raw rows: **{len(rows)}** | Cleaned rows: **{len(dedup_rows)}** | Duplicates removed: **{len(dup_groups)}**",
        f"- Unit conversions applied: **{unit_conversions}** | Outliers flagged (retained): **{len(outlier_records)}**",
        "", "## Missingness & True-Zero Breakdown",
    ]
    for c, ms in missing_summary.items():
        md.append(f"- `{c}`: valid={ms['valid_nonzero']}, true_zero={ms['true_zero']}, ND/LOD={ms['nd_below_lod']}, missing={ms['missing']}")
    out_md = out_dir / "data_quality_report.md"
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")

    summary = {
        "status": "completed",
        "artifacts": {"cleaned_data_csv": str(out_csv), "cleaning_log_json": str(out_log), "data_quality_report_md": str(out_md)},
        "metrics": {"raw_rows": len(rows), "cleaned_rows": len(dedup_rows), "duplicates_removed": len(dup_groups), "outliers_flagged": len(outlier_records)},
        "limitations": [],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
