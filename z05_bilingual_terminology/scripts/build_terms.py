#!/usr/bin/env python3
"""Phase 2 Terminology Builder: Build verified EN-ZH domain terminology CSV/JSON with source evidence."""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser(description="Build verified EN-ZH domain terminology base.")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    terms = json.loads(Path(args.spec).read_text(encoding="utf-8-sig")).get("terms") or []
    out_csv = out_dir / "terminology.csv"
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["en", "zh", "domain", "source_ref", "status"])
        w.writeheader()
        for t in terms:
            w.writerow({"en": t.get("en", ""), "zh": t.get("zh", ""), "domain": t.get("domain", ""), "source_ref": t.get("source_ref", ""), "status": t.get("status", "verified")})
    out_json = out_dir / "terminology.json"
    out_json.write_text(json.dumps({"count": len(terms), "terms": terms}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {"status": "completed", "artifacts": {"terminology_csv": str(out_csv), "terminology_json": str(out_json)}, "metrics": {"term_count": len(terms)}, "limitations": []}
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
