"""Cache-aware dollars, SIMULATED from the recorded uncached traces.

Every run in docs/research was made with prompt caching off (all cache token
fields are zero; this script asserts it). For each planner call we know the
prompt as a list of provenance spans (source, chars, ref). The simulation asks
what the same calls would have been billed with prompt caching on.

Token model. A call's input tokens are split into a fixed head H (tool
definitions plus system prompt, identical on every planner call of a run) and
message tokens. H is the first call's input tokens minus an estimate of the
task statement (task chars times the model's tokens-per-char slope, fitted by
least squares on the full-history planner calls). Message tokens are
apportioned to spans by character share, the same rule the paper uses for
provenance shares. A cache prefix ends on a content-block boundary, so the
task statement and a summary or state block that shares its text block count
as one unit.

Two billing policies, both at the list rates in cam.pricing:

  prefix        The policy the preprint reports. On call k the longest prefix
                of spans unchanged since call k-1 is billed at the cache-read
                rate. Tokens that are new on call k and are still an unchanged
                prefix on call k+1 are billed at the 5-minute cache-write rate
                (they must be written once to be read later). Everything else
                is billed at the input rate. This assumes a cache breakpoint
                at the end of the stable prefix, which a design can place
                because it knows what it will rewrite.

  as_configured The harness as shipped (src/cam/llm.py): one breakpoint on the
                system prompt and one automatic breakpoint on the last block.
                A read can only land where an earlier call wrote, so call k
                reads the whole prompt of an earlier call if that prompt is an
                exact prefix of call k, and otherwise only H. Everything not
                read is written at the cache-write rate. Reported as a
                sensitivity check.

Summariser calls are billed at list price under both policies: their prompt
never repeats. Output tokens are unchanged. Calls within a run are seconds
apart (asserted under 300 s), so the 5-minute cache lifetime never lapses.
The 20-block lookback limit is not modelled.

    python scripts/cache_dollars.py

writes docs/research/preprint-2026-12/cache_dollars_runs.jsonl (one line per
run) and cache_dollars.md (per grid and design).
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict
from typing import Any

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from cam.pricing import PRICES  # noqa: E402

from grids import GRIDS, LABELS, OUT, by_design, load_calls, load_runs, write  # noqa: E402

RUN_DIRS = sorted({d for g in GRIDS.values() for d in g["dirs"]})


def span_key(s: dict[str, Any]) -> tuple:
    return (s["source"], s["chars"], s.get("ref"))


def blocks(spans: list[dict[str, Any]]) -> list[tuple]:
    """Message spans as cacheable units. The summary and the state block are written
    into the same text block as the task statement, so the two spans are one unit:
    when the summary or state changes, the task text in front of it is not reusable."""
    out: list[tuple] = []
    for s in spans:
        if s["source"] == "system":
            continue
        if s["source"] in ("summary", "state") and out and out[-1][0] == "task":
            out[-1] = ("task+" + s["source"], out[-1][1] + s["chars"], None)
        else:
            out.append(span_key(s))
    return out


def lcp_chars(a: list[tuple], b: list[tuple]) -> tuple[int, int]:
    """Characters and number of spans in the longest common prefix of two span lists."""
    chars = n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        chars += x[1]
        n += 1
    return chars, n


def fit_slopes() -> dict[str, float]:
    """Tokens per character by model: least squares on full-history planner calls."""
    pts: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for d in RUN_DIRS:
        design = {r["run_id"]: r["design"] for r in load_runs(d)}
        for c in load_calls(d):
            if c["component"] == "planner" and design.get(c["run_id"]) == "full_history":
                pts[c["model"]].append((sum(s["chars"] for s in c["spans"]), c["input_tokens"]))
    out = {}
    for model, xs in pts.items():
        n = len(xs)
        mx = sum(x for x, _ in xs) / n
        my = sum(y for _, y in xs) / n
        out[model] = sum((x - mx) * (y - my) for x, y in xs) / sum((x - mx) ** 2 for x, _ in xs)
    return out


def simulate_run(calls: list[dict[str, Any]], slope: float) -> dict[str, float]:
    planner = [c for c in calls if c["component"] == "planner"]
    other = [c for c in calls if c["component"] != "planner"]
    model = planner[0]["model"]
    p = PRICES[model]
    list_cost = sum(c["cost_usd"] for c in calls)
    fixed = sum(c["cost_usd"] for c in other)  # summariser, list price

    first = planner[0]
    assert [s["source"] for s in first["spans"]][0] == "system", first["spans"]
    task_chars = sum(s["chars"] for s in first["spans"] if s["source"] != "system")
    head = max(0.0, first["input_tokens"] - slope * task_chars)

    msgs = [blocks(c["spans"]) for c in planner]
    msg_chars = [sum(k[1] for k in m) for m in msgs]
    msg_tok = [max(0.0, c["input_tokens"] - head) for c in planner]

    def tok(k: int, chars: int) -> float:
        return msg_tok[k] * chars / msg_chars[k] if msg_chars[k] else 0.0

    out = {"list": list_cost, "prefix": fixed, "as_configured": fixed,
           "read_prefix": 0.0, "write_prefix": 0.0, "read_as_configured": 0.0, "prompt": 0.0}
    for k, c in enumerate(planner):
        inp, outp = c["input_tokens"], c["output_tokens"]
        out["prompt"] += inp
        # policy: prefix
        read = (min(inp, head + tok(k, lcp_chars(msgs[k - 1], msgs[k])[0]))) if k > 0 else 0.0
        if k + 1 < len(planner):
            stable_next = min(inp, head + tok(k, lcp_chars(msgs[k], msgs[k + 1])[0]))
            wr = max(0.0, stable_next - read)
        else:
            wr = 0.0
        out["prefix"] += (read * p.cache_read + wr * p.cache_write + (inp - read - wr) * p.input + outp * p.output) / 1e6
        out["read_prefix"] += read
        out["write_prefix"] += wr
        # policy: as_configured
        read2 = 0.0
        if k > 0:
            read2 = min(inp, head)
            for j in range(k - 1, -1, -1):
                ch, n = lcp_chars(msgs[j], msgs[k])
                if n == len(msgs[j]):
                    read2 = min(inp, head + tok(k, ch))
                    break
        wr2 = inp - read2
        out["as_configured"] += (read2 * p.cache_read + wr2 * p.cache_write + outp * p.output) / 1e6
        out["read_as_configured"] += read2
    return out


def main() -> None:
    slopes = fit_slopes()
    rows = []
    for d in RUN_DIRS:
        runs = {r["run_id"]: r for r in load_runs(d)}
        calls: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for c in load_calls(d):
            assert c["cache_creation_input_tokens"] == 0 and c["cache_read_input_tokens"] == 0, "trace was cached"
            calls[c["run_id"]].append(c)
        for rid, r in runs.items():
            cs = sorted(calls[rid], key=lambda c: c["ts"])
            ts = [c["ts"] for c in cs]
            assert all(b - a < 300 for a, b in zip(ts, ts[1:])), "gap over the 5-minute cache lifetime"
            sim = simulate_run(cs, slopes[r["model"]])
            assert abs(sim["list"] - r["cost_usd"]) < 1e-6, (rid, sim["list"], r["cost_usd"])
            rows.append({"run_dir": d, "run_id": rid, "task_id": r["task_id"], "design": r["design"], "model": r["model"],
                         "success": r["success"], "cost_list": round(sim["list"], 6),
                         "cost_cache_prefix": round(sim["prefix"], 6), "cost_cache_as_configured": round(sim["as_configured"], 6),
                         "prompt_tokens": sim["prompt"], "read_tokens_prefix": round(sim["read_prefix"]),
                         "write_tokens_prefix": round(sim["write_prefix"]), "read_tokens_as_configured": round(sim["read_as_configured"])})
    write("cache_dollars_runs.jsonl", "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))

    md = ["# Cache-aware dollars, simulated from the recorded traces", "",
          "Not measured with caching enabled. See the docstring of `scripts/cache_dollars.py` for the model.", "",
          "List rates used, US$ per million tokens (platform.claude.com/docs/en/about-claude/pricing, read 2026-12-15):", "",
          "| model | input | 5-minute cache write | cache read | output |", "|---|---|---|---|---|"]
    for m in sorted(slopes):
        p = PRICES[m]
        md.append(f"| {m} | {p.input:g} | {p.cache_write:g} | {p.cache_read:g} | {p.output:g} |")
    md += ["", "Tokens per character fitted on full-history planner calls: " +
           ", ".join(f"{m} {s:.3f}" for m, s in sorted(slopes.items())) + ".", ""]
    by_dir: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_dir[r["run_dir"]].append(r)
    for g, spec in GRIDS.items():
        keep = {r["task_id"] for r in load_runs(spec["tasks_from"])} if spec.get("tasks_from") else None
        rs = [r for d in spec["dirs"] for r in by_dir[d] if keep is None or r["task_id"] in keep]
        md += [f"## {spec['label']} (`{g}`)", "",
               "| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
        for design, ds in by_design(rs).items():
            n = len(ds)
            s = sum(1 for r in ds if r["success"])
            L = sum(r["cost_list"] for r in ds)
            C = sum(r["cost_cache_prefix"] for r in ds)
            A = sum(r["cost_cache_as_configured"] for r in ds)
            share = sum(r["read_tokens_prefix"] for r in ds) / sum(r["prompt_tokens"] for r in ds)
            md.append(f"| {LABELS[design]} | {n} | {s / n:.2f} | {L / n:.4f} | {C / n:.4f} | {1 - C / L:.0%} | "
                      f"{L / s:.4f} | {C / s:.4f} | {share:.2f} | {A / n:.4f} | {A / s:.4f} |")
        md.append("")
    print(write("cache_dollars.md", "\n".join(md)))


if __name__ == "__main__":
    main()
