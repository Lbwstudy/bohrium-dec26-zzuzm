#!/usr/bin/env python3
"""Phase 2 Core: Reference-set alignment, recall calculation, and miss attribution."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def key_of(rec: dict[str, Any]) -> str:
    doi = str(rec.get("doi") or "").strip().lower()
    if doi:
        return f"doi:{doi}"
    return "t:" + re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", str(rec.get("title") or "").lower())


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit search coverage and classify missed reference papers.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data: dict[str, Any] = {}
    if (in_dir / "case.json").is_file():
        case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8"))

    ref_set = case_data.get("reference_set", [])
    hits = case_data.get("retrieved_hits", [])
    hit_keys = {key_of(h) for h in hits if isinstance(h, dict)}

    matched, missed = [], []
    for ref in ref_set:
        if not isinstance(ref, dict):
            continue
        k = key_of(ref)
        if k in hit_keys:
            matched.append({"id": ref.get("id"), "key": k, "title": ref.get("title")})
        else:
            reason = ref.get("miss_reason", "query_term_gap")
            missed.append({"id": ref.get("id"), "key": k, "title": ref.get("title"), "miss_category": reason, "suggested_query": f'"{ref.get("title", "")}"'})

    recall = round(len(matched) / len(ref_set), 4) if ref_set else 0.0
    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "recall": recall,
        "matched_count": len(matched),
        "missed_count": len(missed),
        "matched": matched,
        "missed": missed,
        "uncertainty": ["Finite reference-set comparison only; no live remote recall claimed."],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "recall": recall, "matched": len(matched), "missed": len(missed)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
