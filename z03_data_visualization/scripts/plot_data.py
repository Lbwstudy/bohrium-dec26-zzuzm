#!/usr/bin/env python3
"""Phase 2 Plot: Publication-grade multi-panel visualization (Okabe-Ito, editable SVG, PDF, 300 DPI PNG)."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["svg.fonttype"] = "none"
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Plot publication-grade scientific data visualization.")
    ap.add_argument("--input-csv", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
    with Path(args.input_csv).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    c_grp = str(spec.get("group_col") or "group")
    c_val = str(spec.get("value_col") or "value")
    c_x = str(spec.get("x_col") or "x")
    chart_type = str(spec.get("chart_type") or "bar_points").lower()
    title = str(spec.get("title") or "Scientific Data Visualization")
    ylabel = str(spec.get("ylabel") or c_val)

    fig, ax = plt.subplots(figsize=(6.2, 4.4), dpi=200)
    if chart_type == "scatter_reg":
        xs = [float(r[c_x]) for r in rows if r.get(c_x) and r.get(c_val)]
        ys = [float(r[c_val]) for r in rows if r.get(c_x) and r.get(c_val)]
        ax.scatter(xs, ys, color=OKABE_ITO[0], s=42, alpha=0.85)
        if len(xs) >= 2:
            m, b = np.polyfit(xs, ys, 1)
            xl = np.linspace(min(xs), max(xs), 50)
            ax.plot(xl, m * xl + b, color=OKABE_ITO[1], lw=2.0, label=f"y={m:.2f}x+{b:.2f}")
            ax.legend(frameon=False)
        ax.set_xlabel(c_x, fontweight="bold")
    else:
        groups: dict[str, list[float]] = {}
        for r in rows:
            g = str(r.get(c_grp, "")).strip()
            try:
                v = float(str(r.get(c_val, "")).strip())
                groups.setdefault(g, []).append(v)
            except ValueError:
                pass
        gnames = list(groups.keys())
        xs = np.arange(len(gnames))
        means = [float(np.mean(groups[g])) for g in gnames]
        sds = [float(np.std(groups[g], ddof=1)) if len(groups[g]) > 1 else 0.0 for g in gnames]
        ax.bar(xs, means, yerr=sds, capsize=5, color=[OKABE_ITO[i % len(OKABE_ITO)] for i in range(len(gnames))], alpha=0.82, edgecolor="#1E293B")
        rng = np.random.default_rng(42)
        for i, g in enumerate(gnames):
            pts = groups[g]
            ax.scatter(xs[i] + rng.uniform(-0.12, 0.12, size=len(pts)), pts, color="#0F172A", s=24, zorder=3)
        ax.set_xticks(xs)
        ax.set_xticklabels([f"{g}\n(n={len(groups[g])})" for g in gnames], fontweight="bold")

    ax.set_ylabel(ylabel, fontweight="bold")
    ax.set_title(title, fontweight="bold")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()

    out_svg, out_pdf, out_png = out_dir / "figure.svg", out_dir / "figure.pdf", out_dir / "figure.png"
    fig.savefig(str(out_svg), format="svg")
    fig.savefig(str(out_pdf), format="pdf")
    fig.savefig(str(out_png), format="png", dpi=300)
    plt.close(fig)

    summary = {
        "status": "completed",
        "artifacts": {"figure_svg": str(out_svg), "figure_pdf": str(out_pdf), "figure_png": str(out_png)},
        "metrics": {"chart_type": chart_type, "rows_plotted": len(rows)},
        "limitations": [],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
