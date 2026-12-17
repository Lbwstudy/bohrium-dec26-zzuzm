#!/usr/bin/env python3
"""Phase 2 Core: Workorder-driven scientific table cleaning, IQR outlier flagging, zero silent imputation."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

SENTINELS = {"", "na", "n/a", "nan", "null", "none", "nd", "n.d.", "<lod", "-999", "-9999", "."}


def read_csv_auto(path: Path) -> tuple[list[dict[str, str]], list[str], str]:
    for enc in ("utf-8-sig", "utf-8", "gbk", "gb18030"):
        try:
            with path.open("r", encoding=enc, newline="") as f:
                r = csv.DictReader(f)
                rows = list(r)
                return rows, list(r.fieldnames or []), enc
        except UnicodeDecodeError:
            continue
    return [], [], "encoding_failed"


def quantile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    idx = q * (n - 1)
    lo = int(idx)
    hi = min(lo + 1, n - 1)
    frac = idx - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def main() -> int:
    ap = argparse.ArgumentParser(description="Clean scientific tables without silent imputation.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    case_data: dict[str, Any] = {}
    if (in_dir / "case.json").is_file():
        case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8"))

    csv_files = sorted(in_dir.glob("*.csv"))
    rows, cols, enc = read_csv_auto(csv_files[0]) if csv_files else ([], [], "none")
    pk = case_data.get("primary_key")
    unit_factors = case_data.get("unit_conversions", {})

    seen_pk: set[str] = set()
    cleaned_rows: list[dict[str, str]] = []
    dup_count = 0
    sentinel_counts = {c: 0 for c in cols}
    true_zero_counts = {c: 0 for c in cols}

    for row in rows:
        if pk and pk in row:
            k = str(row[pk]).strip()
            if k in seen_pk:
                dup_count += 1
                continue
            seen_pk.add(k)
        new_row = {}
        for c in cols:
            v = str(row.get(c, "")).strip()
            if v.lower() in SENTINELS:
                sentinel_counts[c] += 1
                new_row[c] = ""
            else:
                if v in ("0", "0.0", "0.00"):
                    true_zero_counts[c] += 1
                if c in unit_factors:
                    try:
                        v = str(round(float(v) * float(unit_factors[c]), 6))
                    except ValueError:
                        pass
                new_row[c] = v
        cleaned_rows.append(new_row)

    iqr_outliers: dict[str, list[dict[str, Any]]] = {}
    for c in cols:
        vals: list[tuple[int, float]] = []
        for idx, r in enumerate(cleaned_rows):
            if r[c] != "":
                try:
                    vals.append((idx, float(r[c])))
                except ValueError:
                    pass
        if len(vals) >= 4:
            s = sorted(v for _, v in vals)
            q1, q3 = quantile(s, 0.25), quantile(s, 0.75)
            iqr = q3 - q1
            lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            flagged = [{"row_index": idx, "value": v} for idx, v in vals if v < lo or v > hi]
            if flagged:
                iqr_outliers[c] = flagged

    cleaned_csv = out_dir / "cleaned_table.csv"
    if cols:
        with cleaned_csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(cleaned_rows)

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "source_encoding": enc,
        "raw_rows": len(rows),
        "cleaned_rows": len(cleaned_rows),
        "duplicates_removed": dup_count,
        "missing_sentinel_counts": sentinel_counts,
        "true_zero_counts": true_zero_counts,
        "iqr_outliers": iqr_outliers,
        "unit_conversions_applied": unit_factors,
        "silent_imputation_performed": False,
        "artifacts": {"cleaned_table": str(cleaned_csv)},
    }
    (out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "raw": len(rows), "cleaned": len(cleaned_rows), "outliers": sum(len(v) for v in iqr_outliers.values())}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
