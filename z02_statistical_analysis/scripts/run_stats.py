#!/usr/bin/env python3
"""Phase 2 Stats: Assumption-first hypothesis testing, effect sizes, FDR correction & summary plot."""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["svg.fonttype"] = "none"


def cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return 0.0
    sp = math.sqrt(((na - 1) * float(np.var(a, ddof=1)) + (nb - 1) * float(np.var(b, ddof=1))) / (na + nb - 2))
    return (float(np.mean(a)) - float(np.mean(b))) / max(1e-12, sp)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run assumption-first statistical analysis.")
    ap.add_argument("--input-csv", required=True)
    ap.add_argument("--plan", required=True, help="analysis_plan.json")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8-sig"))
    c_grp = str(plan.get("group_col") or "group")
    outcomes = list(plan.get("outcomes") or [plan.get("value_col") or "value"])
    paired = bool(plan.get("paired", False))

    with Path(args.input_csv).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    from scipy import stats as sp_stats  # type: ignore

    results: list[dict[str, Any]] = []
    for oc in outcomes:
        groups_map: dict[str, list[float]] = {}
        for r in rows:
            g = str(r.get(c_grp, "")).strip()
            try:
                v = float(str(r.get(oc, "")).strip())
            except ValueError:
                continue
            if g and math.isfinite(v):
                groups_map.setdefault(g, []).append(v)
        g_names = list(plan.get("groups") or list(groups_map.keys()))
        arrays = [np.array(groups_map.get(g, []), dtype=float) for g in g_names]
        arrays = [a for a in arrays if len(a) > 0]
        if len(arrays) < 2:
            continue

        norm_p = [float(sp_stats.shapiro(a)[1]) if 3 <= len(a) <= 5000 else 1.0 for a in arrays]
        all_normal = all(p >= 0.05 for p in norm_p)
        lev_p = float(sp_stats.levene(*arrays)[1]) if all(len(a) >= 2 for a in arrays) else 1.0

        if len(arrays) == 2:
            a, b = arrays[0], arrays[1]
            if paired and len(a) == len(b):
                if all_normal:
                    stat, pval = sp_stats.ttest_rel(a, b)
                    tname = "Paired t-test"
                else:
                    stat, pval = sp_stats.wilcoxon(a, b)
                    tname = "Wilcoxon signed-rank"
            elif all_normal:
                eq_var = lev_p >= 0.05
                stat, pval = sp_stats.ttest_ind(a, b, equal_var=eq_var)
                tname = "Student t-test" if eq_var else "Welch t-test"
            else:
                stat, pval = sp_stats.mannwhitneyu(a, b, alternative="two-sided")
                tname = "Mann-Whitney U"
            eff = cohens_d(a, b)
        else:
            if all_normal and lev_p >= 0.05:
                stat, pval = sp_stats.f_oneway(*arrays)
                tname = "One-way ANOVA"
            else:
                stat, pval = sp_stats.kruskal(*arrays)
                tname = "Kruskal-Wallis H"
            eff = 0.0

        results.append({
            "outcome": oc, "test": tname, "statistic": round(float(stat), 4),
            "p_value": float(pval), "effect_size_d": round(eff, 4),
            "shapiro_p": [round(x, 4) for x in norm_p], "levene_p": round(lev_p, 4),
            "group_n": {g: len(groups_map.get(g, [])) for g in g_names},
        })

    # BH-FDR adjustment
    m = len(results)
    if m > 0:
        order = sorted(range(m), key=lambda i: results[i]["p_value"])
        prev = 1.0
        for rank_rev, idx in enumerate(reversed(order)):
            rank = m - rank_rev
            q = min(prev, results[idx]["p_value"] * m / rank)
            results[idx]["p_fdr"] = round(q, 6)
            prev = q

    # Summary plot
    fig, ax = plt.subplots(figsize=(5.5, 4.0), dpi=200)
    if results:
        names = [r["outcome"] for r in results]
        pvals = [-math.log10(max(1e-12, r["p_value"])) for r in results]
        ax.barh(names, pvals, color="#1D4ED8")
        ax.axvline(-math.log10(0.05), color="#DC2626", linestyle="--", label="p = 0.05")
        ax.set_xlabel("-log10(p-value)", fontweight="bold")
        ax.set_title("Statistical Significance Summary", fontweight="bold")
        ax.legend(frameon=False)
    fig.tight_layout()
    out_svg = out_dir / "stats_summary.svg"
    out_png = out_dir / "stats_summary.png"
    fig.savefig(str(out_svg), format="svg")
    fig.savefig(str(out_png), format="png", dpi=200)
    plt.close(fig)

    out_json = out_dir / "stats_results.json"
    out_json.write_text(json.dumps({"results": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# Statistical Analysis Report", "", "| Outcome | Test | Statistic | p-value | p_FDR | Effect Size (d) |", "| :--- | :--- | ---: | ---: | ---: | ---: |"]
    for r in results:
        md.append(f"| {r['outcome']} | {r['test']} | {r['statistic']} | {r['p_value']:.4g} | {r.get('p_fdr', r['p_value']):.4g} | {r['effect_size_d']} |")
    md.append("\n> Note: Statistical significance does not imply causal proof or clinical/practical magnitude.")
    out_md = out_dir / "statistical_report.md"
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")

    summary = {
        "status": "completed",
        "artifacts": {"stats_results_json": str(out_json), "statistical_report_md": str(out_md), "stats_summary_svg": str(out_svg), "stats_summary_png": str(out_png)},
        "metrics": {"outcomes_tested": len(results)},
        "limitations": ["Observational comparisons do not establish causality."],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
