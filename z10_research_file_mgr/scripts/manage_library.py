#!/usr/bin/env python3
"""Phase 2 Core: SHA-256 deduplication, version tracking, and research library inventory."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Inventory research files, deduplicate by SHA-256, and track versions.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    seen_hashes: dict[str, str] = {}
    inventory, duplicates = [], []

    for p in sorted(in_dir.rglob("*")):
        if not p.is_file() or p.name in ("case.json", "task.md"):
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        rel = p.relative_to(in_dir).as_posix()
        if h in seen_hashes:
            duplicates.append({"file": rel, "duplicate_of": seen_hashes[h], "sha256": h})
        else:
            seen_hashes[h] = rel
            inventory.append({"file": rel, "bytes": p.stat().st_size, "sha256": h})

    (out_dir / "inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")
    (out_dir / "dedup_report.json").write_text(json.dumps(duplicates, indent=2), encoding="utf-8")
    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "unique_files": len(inventory),
        "exact_duplicates": len(duplicates),
        "artifacts": {"inventory": str(out_dir / "inventory.json"), "dedup_report": str(out_dir / "dedup_report.json")},
    }
    (out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "unique": len(inventory), "dups": len(duplicates)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
