"""95% bootstrap confidence intervals: resample tasks, 10,000 resamples.

For every grid and design: success rate, tokens per solved task, dollars per
solved task and dollars per run (list price and simulated cache-aware), with
percentile intervals from resampling tasks with replacement. For the headline
comparisons the two designs are resampled together on the same tasks (paired),
and the interval is on the relative difference of the ratio metric.

"Per solved task" is the total over all runs divided by the number of solved
and grounded runs, the paper's definition. A resample with no solved run has
no defined value; the count of such resamples is reported (it is zero
everywhere except where noted in the output).

    python scripts/cache_dollars.py   # first: writes the per-run cache dollars
    python scripts/bootstrap_ci.py

writes docs/research/preprint-2026-12/bootstrap.json and bootstrap.md.
The random seed is fixed, so the output is reproducible.
"""
from __future__ import annotations

import json
import os

import numpy as np

from grids import GRIDS, LABELS, OUT, by_design, grid_runs, write

B = 10_000
SEED = 20261215

# (key, description, grid A, design A, grid B, design B, metric): relative difference of A against B
COMPARISONS = [
    ("summarised_vs_full_6hop_tokens", "summarised vs full history, 6-hop, tokens per solved task (published: 12% fewer)",
     "sonnet-6hop", "summarised", "sonnet-6hop", "full_history", "tok_succ"),
    ("opus_state_vs_full_6hop_dollars", "Opus task state vs full history, 6-hop, list dollars per solved task (published: 25% fewer)",
     "opus-6hop", "task_state", "opus-6hop", "full_history", "usd_succ"),
    ("opus_state_vs_full_6hop_tokens", "Opus task state vs full history, 6-hop, tokens per solved task (published: 29% fewer)",
     "opus-6hop", "task_state", "opus-6hop", "full_history", "tok_succ"),
    ("sameturn_vs_full_4hop_tokens", "same-turn rule vs full history, 4-hop, tokens per solved task (published: 10% below)",
     "forced-same-4hop", "task_state_forced_sameturn", "sonnet-4hop", "full_history", "tok_succ"),
    ("sameturn_vs_full_6hop_tokens", "same-turn rule vs full history, 6-hop pooled, tokens per solved task (published: 13% below)",
     "forced-same-6hop", "task_state_forced_sameturn", "sonnet-6hop", "full_history", "tok_succ"),
    ("septurn_vs_full_6hop_s0_tokens", "separate-turn rule vs full history, 6-hop seed 0, tokens per solved task (published: 31% above)",
     "forced-sep-6hop-s0", "task_state_forced", "sonnet-6hop-s0", "full_history", "tok_succ"),
    ("sameturn_vs_state_6hop_tokens", "same-turn rule vs plain task state, 6-hop pooled, tokens per solved task (published: 9% below)",
     "forced-same-6hop", "task_state_forced_sameturn", "sonnet-6hop", "task_state", "tok_succ"),
    # dollars per solved task, list and cache-aware, each design against full history
    *[(f"{d}_vs_full_{w}_{m}", f"{LABELS[d]} vs full history, {w}, {lab} per solved task", g, d, g, "full_history", m)
      for g, w in (("sonnet-4hop", "sonnet-4hop"), ("sonnet-6hop", "sonnet-6hop"), ("opus-6hop", "opus-6hop"))
      for d in ("summarised", "retrieval", "task_state")
      for m, lab in (("usd_succ", "list dollars"), ("cache_succ", "cache-aware dollars"), ("tok_succ", "tokens"))
      if not (g == "sonnet-6hop" and d == "summarised" and m == "tok_succ")
      and not (g == "opus-6hop" and d == "task_state" and m in ("usd_succ", "tok_succ"))],
    ("sameturn_vs_full_4hop_usd", "same-turn rule vs full history, 4-hop, list dollars per solved task",
     "forced-same-4hop", "task_state_forced_sameturn", "sonnet-4hop", "full_history", "usd_succ"),
    ("sameturn_vs_full_6hop_usd", "same-turn rule vs full history, 6-hop pooled, list dollars per solved task",
     "forced-same-6hop", "task_state_forced_sameturn", "sonnet-6hop", "full_history", "usd_succ"),
    ("sameturn_vs_full_4hop_cache", "same-turn rule vs full history, 4-hop, cache-aware dollars per solved task",
     "forced-same-4hop", "task_state_forced_sameturn", "sonnet-4hop", "full_history", "cache_succ"),
    ("sameturn_vs_full_6hop_cache", "same-turn rule vs full history, 6-hop pooled, cache-aware dollars per solved task",
     "forced-same-6hop", "task_state_forced_sameturn", "sonnet-6hop", "full_history", "cache_succ"),
]


def load_cache() -> dict[str, dict]:
    with open(os.path.join(OUT, "cache_dollars_runs.jsonl")) as f:
        return {r["run_id"]: r for r in map(json.loads, f)}


def arrays(runs: list[dict], cache: dict[str, dict]) -> dict[str, np.ndarray]:
    runs = sorted(runs, key=lambda r: r["task_id"])
    assert len({r["task_id"] for r in runs}) == len(runs), "one run per task expected"
    return {
        "task": np.array([r["task_id"] for r in runs]),
        "succ": np.array([1.0 if r["success"] else 0.0 for r in runs]),
        "tok": np.array([float(r["total_tokens"]) for r in runs]),
        "usd": np.array([r["cost_usd"] for r in runs]),
        "cache": np.array([cache[r["run_id"]]["cost_cache_prefix"] for r in runs]),
        "cache_cfg": np.array([cache[r["run_id"]]["cost_cache_as_configured"] for r in runs]),
    }


def metric(a: dict[str, np.ndarray], idx: np.ndarray | None, name: str) -> np.ndarray:
    pick = (lambda x: x[idx].sum(axis=-1)) if idx is not None else (lambda x: x.sum())
    n = idx.shape[-1] if idx is not None else len(a["succ"])
    s = pick(a["succ"])
    with np.errstate(divide="ignore", invalid="ignore"):
        if name == "success":
            return s / n
        if name == "tok_succ":
            return np.where(s > 0, pick(a["tok"]) / s, np.nan)
        if name == "usd_succ":
            return np.where(s > 0, pick(a["usd"]) / s, np.nan)
        if name == "cache_succ":
            return np.where(s > 0, pick(a["cache"]) / s, np.nan)
        if name == "cache_cfg_succ":
            return np.where(s > 0, pick(a["cache_cfg"]) / s, np.nan)
        if name == "usd_run":
            return pick(a["usd"]) / n
        if name == "cache_run":
            return pick(a["cache"]) / n
        if name == "cache_cfg_run":
            return pick(a["cache_cfg"]) / n
    raise KeyError(name)


def ci(x: np.ndarray) -> tuple[float, float, int]:
    bad = int(np.isnan(x).sum())
    lo, hi = np.nanpercentile(x, [2.5, 97.5])
    return float(lo), float(hi), bad


def main() -> None:
    cache = load_cache()
    rng = np.random.default_rng(SEED)
    data = {g: {d: arrays(rs, cache) for d, rs in by_design(grid_runs(g)).items()} for g in GRIDS}
    out: dict = {"resamples": B, "seed": SEED, "grids": {}, "comparisons": {}}
    names = ["success", "tok_succ", "usd_succ", "cache_succ", "cache_cfg_succ", "usd_run", "cache_run", "cache_cfg_run"]
    md = ["# Bootstrap confidence intervals", "",
          f"95% percentile intervals, {B:,} resamples of tasks with replacement, seed {SEED}. Computed by `scripts/bootstrap_ci.py`.", ""]
    for g, designs in data.items():
        out["grids"][g] = {}
        md += [f"## {GRIDS[g]['label']} (`{g}`)", "",
               "| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |",
               "|---|---|---|---|---|---|---|---|"]
        for d, a in designs.items():
            n = len(a["succ"])
            idx = rng.integers(0, n, size=(B, n))
            row = {"tasks": n}
            for m in names:
                lo, hi, bad = ci(metric(a, idx, m))
                row[m] = {"value": float(metric(a, None, m)), "lo": lo, "hi": hi, "undefined_resamples": bad}
            out["grids"][g][d] = row
            f = lambda m, s=1.0, p=2: f"{row[m]['value'] * s:.{p}f} [{row[m]['lo'] * s:.{p}f}, {row[m]['hi'] * s:.{p}f}]"
            md.append(f"| {LABELS[d]} | {n} | {f('success')} | {f('tok_succ', 1e-3, 1)}k | {f('usd_succ', 1, 3)} | {f('cache_succ', 1, 3)} | "
                      f"{f('usd_run', 1, 3)} | {f('cache_run', 1, 3)} |")
        md.append("")
    md += ["## Paired comparisons", "",
           "Relative difference of A against B, (A - B) / B, both resampled on the same tasks. "
           "\"Survives\" means the 95% interval excludes zero.", "",
           "| comparison | A vs B | point | 95% interval | survives |", "|---|---|---|---|---|"]
    for key, desc, ga, da, gb, db, m in COMPARISONS:
        a, b = data[ga][da], data[gb][db]
        assert list(a["task"]) == list(b["task"]), key
        n = len(a["succ"])
        idx = rng.integers(0, n, size=(B, n))
        point = float(metric(a, None, m) / metric(b, None, m) - 1)
        lo, hi, bad = ci(metric(a, idx, m) / metric(b, idx, m) - 1)
        out["comparisons"][key] = {"description": desc, "metric": m, "tasks": n, "point": point, "lo": lo, "hi": hi,
                                   "undefined_resamples": bad, "survives": bool(lo > 0 or hi < 0)}
        md.append(f"| {desc} | {LABELS[da]} vs {LABELS[db]} ({n} tasks) | {point:+.1%} | [{lo:+.1%}, {hi:+.1%}] | "
                  f"{'yes' if lo > 0 or hi < 0 else 'no'}{f' ({bad} undefined)' if bad else ''} |")
    write("bootstrap.json", json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(open(write("bootstrap.md", "\n".join(md) + "\n")).read())


if __name__ == "__main__":
    main()
