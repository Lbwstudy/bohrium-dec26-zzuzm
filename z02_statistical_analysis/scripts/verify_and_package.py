#!/usr/bin/env python3
"""Phase 3 Verify & Package: Build Harbor result.json with output_contract preservation (sci-statistical-analysis-skill)."""

from __future__ import annotations

import argparse
import json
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
    if isinstance(oc, list):
        return [str(x) for x in oc]
    return []


def main() -> int:
    ap = argparse.ArgumentParser(description="Package Harbor result.json.")
    ap.add_argument("--case-json", default="/input/case.json")
    ap.add_argument("--summary-json", required=True)
    ap.add_argument("--out-result", default="/app/output/result.json")
    args = ap.parse_args()

    cp = Path(args.case_json)
    case_data = json.loads(cp.read_text(encoding="utf-8-sig")) if cp.is_file() else {}
    summary = json.loads(Path(args.summary_json).read_text(encoding="utf-8-sig"))
    case_id = case_data.get("case_id") or case_data.get("id") or summary.get("case_id") or "unknown_case"

    res: dict[str, Any] = {
        "case_id": case_id,
        "skill": "sci-statistical-analysis-skill",
        "challenge_id": "challenge-c0e1e220",
        "status": summary.get("status", "completed"),
        "artifacts": summary.get("artifacts", {}),
        "metrics": summary.get("metrics", {}),
        "limitations": summary.get("limitations", []),
    }
    for k in extract_contract(case_data):
        if k not in res:
            res[k] = summary.get(k) or res["artifacts"].get(k) or res["metrics"].get(k)

    out_p = Path(args.out_result)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "status": res["status"], "out_result": str(out_p)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
