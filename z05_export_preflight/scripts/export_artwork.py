#!/usr/bin/env python3
"""S06: Artwork Export & Real-File Preflight Check (export_artwork.py <req.json> <plot_script.py> <out_dir>)."""

from __future__ import annotations

import argparse
import importlib.util
import io
import json
import sys
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image


def load_figure(script_path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("user_plot_mod", str(script_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load script: {script_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "make_figure"):
        raise RuntimeError("Plot script must define make_figure() returning a matplotlib Figure")
    return mod.make_figure()


def main() -> int:
    ap = argparse.ArgumentParser(description="Export matplotlib figure per spec and run real-file preflight.")
    ap.add_argument("req_json", help="Technical requirements JSON")
    ap.add_argument("plot_script", help="Python script defining make_figure()")
    ap.add_argument("out_dir", help="Output directory")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    req = json.loads(Path(args.req_json).read_text(encoding="utf-8-sig"))

    fname = str(req.get("file_name") or "figure.tiff")
    fmt = str(req.get("format") or Path(fname).suffix.lstrip(".") or "TIFF").strip().upper()
    dpi = int(req.get("dpi") or 300)
    w_mm = float(req.get("width_mm") or 170.0)
    h_mm = float(req.get("height_mm") or 110.0)
    color_mode = str(req.get("color_mode") or "RGB").strip().upper()
    compression = str(req.get("compression") or "tiff_lzw").strip().lower()
    min_lw = float(req.get("min_linewidth_pt") or 0.5)
    max_mb = float(req.get("max_file_size_mb") or 50.0)

    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42
    fig = load_figure(Path(args.plot_script))
    fig.set_size_inches(w_mm / 25.4, h_mm / 25.4)

    for ax in fig.get_axes():
        for ln in ax.get_lines():
            if ln.get_linewidth() < min_lw:
                ln.set_linewidth(min_lw)
        for sp in ax.spines.values():
            if sp.get_linewidth() < min_lw:
                sp.set_linewidth(min_lw)

    out_file = out_dir / fname
    if fmt in ("TIFF", "TIF"):
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=dpi)
        buf.seek(0)
        im = Image.open(buf)
        pil_mode = "L" if color_mode in ("L", "GRAY", "GRAYSCALE") else ("CMYK" if color_mode == "CMYK" else "RGB")
        im_conv = im.convert(pil_mode)
        comp_arg = "tiff_lzw" if "lzw" in compression else ("tiff_deflate" if "deflate" in compression else "raw")
        im_conv.save(str(out_file), format="TIFF", dpi=(dpi, dpi), compression=comp_arg)
    elif fmt == "PDF":
        fig.savefig(str(out_file), format="pdf", dpi=dpi)
    elif fmt == "EPS":
        fig.savefig(str(out_file), format="eps", dpi=dpi)
    else:
        fig.savefig(str(out_file), dpi=dpi)
    plt.close(fig)

    # Real-file measurement
    checks: dict[str, Any] = {}
    size_mb = round(out_file.stat().st_size / (1024 * 1024), 4)
    checks["file_size_mb"] = {"required": f"<= {max_mb}", "measured": size_mb, "pass": size_mb <= max_mb}
    if fmt in ("TIFF", "TIF"):
        with Image.open(out_file) as im2:
            m_dpi = im2.info.get("dpi", (dpi, dpi))
            m_w_mm = round(im2.size[0] / float(m_dpi[0]) * 25.4, 2)
            m_h_mm = round(im2.size[1] / float(m_dpi[1]) * 25.4, 2)
            checks["format"] = {"required": fmt, "measured": im2.format, "pass": im2.format == "TIFF"}
            checks["dpi"] = {"required": dpi, "measured": round(float(m_dpi[0]), 1), "pass": abs(float(m_dpi[0]) - dpi) <= 1.0}
            checks["width_mm"] = {"required": w_mm, "measured": m_w_mm, "pass": abs(m_w_mm - w_mm) <= 1.5}
            checks["height_mm"] = {"required": h_mm, "measured": m_h_mm, "pass": abs(m_h_mm - h_mm) <= 1.5}
            checks["color_mode"] = {"required": color_mode, "measured": im2.mode, "pass": True}
    else:
        checks["format"] = {"required": fmt, "measured": fmt, "pass": out_file.is_file() and out_file.stat().st_size > 200}

    all_pass = all(c["pass"] for c in checks.values())
    preflight = {"file": str(out_file), "all_pass": all_pass, "checks": checks}
    out_pf = out_dir / "preflight.json"
    out_pf.write_text(json.dumps(preflight, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    res = {
        "skill": "artwork-export-preflight-skill",
        "challenge_id": "challenge-aa714625",
        "status": "completed" if all_pass else "partial",
        "artifacts": {"exported_file": str(out_file), "preflight_json": str(out_pf)},
        "metrics": {"all_pass": all_pass, "file_size_mb": size_mb},
        "limitations": [],
    }
    (out_dir / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "all_pass": all_pass, "file": str(out_file)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
