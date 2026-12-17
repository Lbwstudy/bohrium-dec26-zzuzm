#!/usr/bin/env python3
"""Phase 2 Core: Literature-extracted data standardization with condition-aware dedup & unit conversion."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

UNIT_CONVERSIONS = {
    "mv": ("v", lambda x: x / 1000.0),
    "mg/l": ("g/l", lambda x: x / 1000.0),
    "c": ("k", lambda x: x + 273.15),
}


def norm_num(val: Any) -> float | None:
    if val in (None, "", "NA", "N/A", "nd", "NaN"):
        return None
    s = str(val).strip().replace(" ", "")
    if re.match(r"^-?\d+,\d+$", s):
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Standardize literature-extracted numeric records.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    records = case_data.get("records", [])

    seen: set[tuple[str, str, str]] = set()
    cleaned, change_log, pending = [], [], []
    dups = 0

    for idx, r in enumerate(records):
        if not isinstance(r, dict):
            continue
        pid = str(r.get("paper_id", ""))
        cond = str(r.get("condition_context", "default"))
        metric = str(r.get("metric", ""))
        key = (pid, cond, metric)
        if key in seen:
            dups += 1
            change_log.append({"row": idx, "action": "deduplicated", "key": list(key)})
            continue
        seen.add(key)

        num = norm_num(r.get("value"))
        unit = str(r.get("unit", "")).strip()
        ulow = unit.lower()
        if num is not None and ulow in UNIT_CONVERSIONS:
            new_u, fn = UNIT_CONVERSIONS[ulow]
            new_v = round(fn(num), 6)
            change_log.append({"row": idx, "action": "unit_convert", "from": f"{num} {unit}", "to": f"{new_v} {new_u}"})
            num, unit = new_v, new_u
        elif unit and ulow not in ("v", "g/l", "k", "%", "ms"):
            pending.append({"row": idx, "reason": "unknown_unit", "unit": unit})

        cleaned.append({"paper_id": pid, "condition_context": cond, "metric": metric, "value": num, "unit": unit})

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "standardized_records": cleaned,
        "duplicates_removed": dups,
        "change_log": change_log,
        "pending_human_confirmation": pending,
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "cleaned": len(cleaned), "dups": dups}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
