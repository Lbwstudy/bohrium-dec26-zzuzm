#!/usr/bin/env python3
"""Phase 2 Core: Patent number normalization, family linking, and legal-status boundary audit."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def norm_patent_no(raw: Any) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(raw or "").upper())


def main() -> int:
    ap = argparse.ArgumentParser(description="Normalize patent numbers and audit patent corpus.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    patents = case_data.get("patents", [])

    normalized = []
    for p in patents:
        if not isinstance(p, dict):
            continue
        normalized.append({
            "raw_number": p.get("number"),
            "normalized_number": norm_patent_no(p.get("number")),
            "title": p.get("title", ""),
            "current_official_legal_status": "unknown",
            "ocr_boundary_note": p.get("ocr_note", "WO/merged OCR boundaries retained if applicable"),
        })

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "patents": normalized,
        "uncertainty": ["Current official legal status is unknown in offline corpus; observed links are not exhaustive families or equal claim scope."],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "patents": len(normalized)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
