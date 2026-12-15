"""Success-against-budget curves and per-source attribution from runs.jsonl.

For a budget B, a run counts as a success only if it answered correctly,
passed the citation guard, and spent at most B tokens in total. Running once
with a generous cap and evaluating at every B post hoc is equivalent to
running under each cap, because the loop stops at the answer.
"""
from __future__ import annotations

import json
import os
from collections import defaultdict
from typing import Any

from .schema import read_jsonl

SOURCE_ORDER = ["system", "task", "assistant", "tool_output", "self_note", "summary", "retrieval", "state", "stub", "rule"]


def budget_grid(runs: list[dict[str, Any]], points: int = 40) -> list[int]:
    hi = max((r["total_tokens"] for r in runs), default=1000)
    lo = min((r["total_tokens"] for r in runs if r["total_tokens"] > 0), default=100)
    import math

    return [int(round(math.exp(math.log(lo) + (math.log(hi * 1.05) - math.log(lo)) * i / (points - 1)))) for i in range(points)]


def success_vs_budget(runs: list[dict[str, Any]], grid: list[int]) -> dict[str, list[float]]:
    by_design: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in runs:
        by_design[r["design"]].append(r)
    out = {}
    for d, rs in by_design.items():
        out[d] = [sum(1 for r in rs if r["success"] and r["total_tokens"] <= b) / len(rs) for b in grid]
    return out


def summary_table(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_design: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in runs:
        by_design[r["design"]].append(r)
    rows = []
    for d, rs in sorted(by_design.items()):
        n = len(rs)
        succ = [r for r in rs if r["success"]]
        row = {
            "design": d, "runs": n,
            "success": len(succ) / n,
            "grounded_of_answered": (sum(1 for r in rs if r["grounded"]) / max(1, sum(1 for r in rs if r["answer"] is not None))),
            "mean_tokens": sum(r["total_tokens"] for r in rs) / n,
            "mean_prompt_tokens": sum(r["prompt_tokens"] for r in rs) / n,
            "mean_steps": sum(r["steps"] for r in rs) / n,
            "mean_cost_usd": sum(r["cost_usd"] for r in rs) / n,
            "cost_per_success_usd": (sum(r["cost_usd"] for r in rs) / len(succ)) if succ else float("inf"),
            "tokens_per_success": (sum(r["total_tokens"] for r in rs) / len(succ)) if succ else float("inf"),
        }
        src = defaultdict(float)
        for r in rs:
            for k, v in r.get("tokens_by_source", {}).items():
                src[k] += v
        tot = sum(src.values()) or 1.0
        row["prompt_share_by_source"] = {k: src[k] / tot for k in SOURCE_ORDER if k in src}
        rows.append(row)
    return rows


def write_report(run_dir: str, points: int = 40) -> str:
    runs = read_jsonl(os.path.join(run_dir, "runs.jsonl"))
    if not runs:
        raise SystemExit("no runs found")
    grid = budget_grid(runs, points)
    curves = success_vs_budget(runs, grid)
    rows = summary_table(runs)
    _plot_curves(grid, curves, os.path.join(run_dir, "success_vs_budget.png"))
    _plot_sources(rows, os.path.join(run_dir, "prompt_share_by_source.png"))
    md = ["# Results", "", f"Runs: {len(runs)}  Model: {runs[0]['model']}", "",
          "| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['design']} | {r['runs']} | {r['success']:.2f} | {r['grounded_of_answered']:.2f} | {r['mean_tokens']:.0f} | "
                  f"{r['mean_prompt_tokens']:.0f} | {r['mean_steps']:.1f} | ${r['mean_cost_usd']:.4f} | {r['tokens_per_success']:.0f} |")
    md += ["", "## Prompt tokens by source (estimated share)", "",
           "| design | " + " | ".join(SOURCE_ORDER) + " |", "|---|" + "---|" * len(SOURCE_ORDER)]
    for r in rows:
        md.append(f"| {r['design']} | " + " | ".join(f"{r['prompt_share_by_source'].get(s, 0):.2f}" for s in SOURCE_ORDER) + " |")
    md += ["", "## Success against token budget", "", "![](success_vs_budget.png)", "", "![](prompt_share_by_source.png)", ""]
    with open(os.path.join(run_dir, "results.md"), "w") as f:
        f.write("\n".join(md))
    with open(os.path.join(run_dir, "results.json"), "w") as f:
        json.dump({"grid": grid, "curves": curves, "table": rows}, f, indent=1)
    return os.path.join(run_dir, "results.md")


def _plot_curves(grid, curves, path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 4))
    for d, ys in sorted(curves.items()):
        ax.plot(grid, ys, label=d, drawstyle="steps-post")
    ax.set_xscale("log"); ax.set_xlabel("token budget per task (log)"); ax.set_ylabel("tasks solved and grounded")
    ax.set_ylim(0, 1.02); ax.grid(True, alpha=0.3); ax.legend()
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def _plot_sources(rows, path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 4))
    designs = [r["design"] for r in rows]
    bottom = [0.0] * len(rows)
    for s in SOURCE_ORDER:
        vals = [r["prompt_share_by_source"].get(s, 0.0) for r in rows]
        if not any(vals):
            continue
        ax.bar(designs, vals, bottom=bottom, label=s)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_ylabel("share of prompt tokens (estimated)"); ax.legend(fontsize=8); ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
