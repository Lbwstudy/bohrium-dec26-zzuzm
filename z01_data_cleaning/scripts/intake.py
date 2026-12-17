#!/usr/bin/env python3
"""Phase 1 Intake: Inspect /input/case.json, task.md, and all input artifacts."""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from pathlib import Path
from typing import Any

MISSING_TOKENS = {"", "na", "n/a", "nan", "null", "none", "nd", "n.d.", "<lod", "-999", "-9999", "."}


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


def read_text_with_fallback(path: Path) -> tuple[str, str]:
    for enc in ("utf-8-sig", "utf-8", "gbk", "gb18030"):
        try:
            return path.read_text(encoding=enc), enc
        except UnicodeDecodeError:
            continue
    return "", "encoding_failed"


def inspect_file(path: Path) -> dict[str, Any]:
    suf = path.suffix.lower()
    info: dict[str, Any] = {"path": str(path), "name": path.name, "ext": suf, "bytes": path.stat().st_size}
    if suf in (".csv", ".tsv"):
        delim = "\t" if suf == ".tsv" else ","
        for enc in ("utf-8-sig", "utf-8", "gbk", "gb18030"):
            try:
                with path.open("r", encoding=enc, newline="") as f:
                    rows = list(csv.DictReader(f, delimiter=delim))
                cols = list(rows[0].keys()) if rows else []
                miss = {c: sum(1 for r in rows if str(r.get(c, "")).strip().lower() in MISSING_TOKENS) for c in cols}
                info.update({"kind": "table", "encoding": enc, "columns": cols, "row_count": len(rows), "missing_counts": miss})
                return info
            except UnicodeDecodeError:
                continue
        info["error"] = "encoding_failed"
    elif suf in (".json", ".jsonl"):
        txt, enc = read_text_with_fallback(path)
        info.update({"kind": "json", "encoding": enc})
        if suf == ".json":
            try:
                obj = json.loads(txt)
                info["top_keys"] = list(obj.keys()) if isinstance(obj, dict) else f"list[{len(obj)}]"
            except Exception as e:
                info["error"] = str(e)
        else:
            lines = [ln for ln in txt.splitlines() if ln.strip()]
            info["line_count"] = len(lines)
    elif suf in (".db", ".sqlite", ".sqlite3"):
        info["kind"] = "sqlite"
        try:
            conn = sqlite3.connect(str(path))
            tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            info["tables"] = tables
            conn.close()
        except Exception as e:
            info["error"] = str(e)
    elif suf in (".md", ".txt", ".svg", ".tex", ".yaml", ".yml"):
        txt, enc = read_text_with_fallback(path)
        info.update({"kind": "text", "encoding": enc, "chars": len(txt), "lines": len(txt.splitlines())})
    else:
        info["kind"] = "binary_or_other"
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase 1 Intake: inspect /input/case.json, task.md, and all input files.")
    ap.add_argument("--input-dir", default="/input", help="Input directory containing case.json and task.md")
    ap.add_argument("--out", default="/app/work/intake_manifest.json", help="Output intake manifest JSON path")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_path = in_dir / "case.json"
    case_data: dict[str, Any] = {}
    if case_path.is_file():
        txt, _ = read_text_with_fallback(case_path)
        case_data = json.loads(txt)

    task_md = ""
    if (in_dir / "task.md").is_file():
        task_md, _ = read_text_with_fallback(in_dir / "task.md")

    files = [inspect_file(p) for p in sorted(in_dir.rglob("*")) if p.is_file()] if in_dir.is_dir() else []
    manifest = {
        "case_id": case_data.get("case_id", "unknown"),
        "required_fields": extract_contract(case_data),
        "task_md_chars": len(task_md),
        "file_count": len(files),
        "files": files,
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "case_id": manifest["case_id"], "file_count": len(files), "required_fields": manifest["required_fields"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
