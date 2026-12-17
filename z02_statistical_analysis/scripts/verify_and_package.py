#!/usr/bin/env python3
"""Phase 3 Verify & Package: Validate result.json against case.json output_contract and check artifacts."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

SECRET_PATS = [
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\basp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
]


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


def check_artifact_path(val: Any, errors: list[str], label: str) -> None:
    if isinstance(val, str) and val.strip():
        p = Path(val)
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f"Referenced artifact missing or empty ({label}): {val}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase 3 Verify: validate result.json and referenced artifacts.")
    ap.add_argument("--case-json", default="/input/case.json")
    ap.add_argument("--result-json", default="/app/output/result.json")
    ap.add_argument("--out-report", default="/app/work/verify_report.json")
    args = ap.parse_args()

    errors: list[str] = []
    case_data: dict[str, Any] = {}
    if Path(args.case_json).is_file():
        case_data = json.loads(Path(args.case_json).read_text(encoding="utf-8"))

    res_p = Path(args.result_json)
    if not res_p.is_file():
        errors.append(f"Missing result.json: {res_p}")
        res_data: dict[str, Any] = {}
    else:
        raw = res_p.read_text(encoding="utf-8")
        for pat in SECRET_PATS:
            if pat.search(raw):
                errors.append("Potential secret token detected in result.json")
        res_data = json.loads(raw)

    expected_cid = case_data.get("case_id")
    if expected_cid and res_data.get("case_id") != expected_cid:
        errors.append(f"case_id mismatch: expected {expected_cid}, got {res_data.get('case_id')}")

    for field in extract_contract(case_data):
        if field not in res_data:
            errors.append(f"Missing required output_contract field: {field}")

    arts = res_data.get("artifacts")
    if isinstance(arts, dict):
        for k, v in arts.items():
            check_artifact_path(v, errors, f"artifacts.{k}")
    for k in ("style_registry", "asset_stage_mapping"):
        if k in res_data:
            check_artifact_path(res_data[k], errors, k)
    if isinstance(res_data.get("unified_files"), list):
        for idx, v in enumerate(res_data["unified_files"]):
            check_artifact_path(v, errors, f"unified_files[{idx}]")

    report = {"passed": len(errors) == 0, "errors": errors, "case_id": res_data.get("case_id")}
    rep_p = Path(args.out_report)
    rep_p.parent.mkdir(parents=True, exist_ok=True)
    rep_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
