#!/usr/bin/env python3
"""Phase 2 Core: Scientific figure & original table parser with missing-pixel gap reporting."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect scientific figure images and original tables.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}

    images_info = []
    for img_p in sorted(in_dir.glob("*.png")) + sorted(in_dir.glob("*.jpg")):
        info: dict[str, Any] = {"file": img_p.name, "bytes": img_p.stat().st_size}
        try:
            from PIL import Image
            with Image.open(img_p) as im:
                info["width"], info["height"] = im.size
                info["mode"] = im.mode
        except Exception as e:
            info["pil_error"] = str(e)
        images_info.append(info)

    tables_info = []
    for csv_p in sorted(in_dir.glob("*.csv")):
        with csv_p.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        tables_info.append({"file": csv_p.name, "row_count": len(rows), "columns": list(rows[0].keys()) if rows else []})

    expected_figs = case_data.get("expected_figures", [])
    present_names = {x["file"] for x in images_info}
    missing_gaps = [f for f in expected_figs if f not in present_names]

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "images_parsed": images_info,
        "tables_parsed": tables_info,
        "missing_pixel_gaps": missing_gaps,
        "uncertainty": ["Unprovided figure pixels are reported in missing_pixel_gaps, never fabricated."],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "images": len(images_info), "tables": len(tables_info), "gaps": len(missing_gaps)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
