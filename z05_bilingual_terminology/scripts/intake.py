#!/usr/bin/env python3
"""Phase 1 Intake: Inspect /input/case.json, task.md, and input materials (bilingual-terminology-skill)."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any

def extract_contract(case_data: dict[str, Any]) -> list[str]:
    oc = case_data.get("output_contract")
    if isinstance(oc, dict):
        if isinstance(oc.get("required_fields"), list):
            return [str(x) for x in oc["required_fields"]]
        for k in ("fields", "properties"):
            if isinstance(oc.get(k), dict):
                return list(oc[k].keys())
        return [str(k) for k in oc.keys()]
    return [str(x) for x in oc] if isinstance(oc, list) else []

def main() -> int:
    ap = argparse.ArgumentParser(description="Phase 1 intake.")
    ap.add_argument("--case-json", default="/input/case.json")
    ap.add_argument("--input-dir")
    ap.add_argument("--out", default="/app/work/intake.json")
    args = ap.parse_args()
    cp = Path(args.case_json)
    case_data = json.loads(cp.read_text(encoding="utf-8-sig")) if cp.is_file() else {}
    in_dir = Path(args.input_dir) if args.input_dir else (cp.parent if cp.is_file() else Path("/input"))
    files = [str(p) for p in sorted(in_dir.rglob("*")) if p.is_file() and p.name not in ("case.json", "task.md")] if in_dir.is_dir() else []
    rep = {"ok": True, "skill": "bilingual-terminology-skill", "case_id": case_data.get("case_id") or case_data.get("id") or "unknown_case", "required_output_fields": extract_contract(case_data), "files": files}
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "case_id": rep["case_id"], "files": len(files)}, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
