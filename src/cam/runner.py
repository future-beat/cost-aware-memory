"""Run a grid of designs x tasks, append JSONL traces, resume on restart."""
from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import asdict
from typing import Any

import yaml

from .agent import RunConfig, run_task
from .llm import make_backend
from .memory import DESIGNS
from .schema import read_jsonl, to_json
from .tasks.records import RecordsTaskFamily, grade

DEFAULT_CONFIG: dict[str, Any] = {
    "name": "pilot",
    "model": "claude-opus-5-5",
    "summariser_model": None,       # defaults to model
    "designs": ["full_history", "summarised", "retrieval", "task_state"],
    "design_params": {},
    "tasks": {"family": "records", "n_tasks": 10, "hops": 4, "n_docs": 240, "seed": 0, "orders_per_customer": None},
    "seeds": [0],
    "max_steps": 25,
    "max_total_tokens": 400000,
    "max_output_tokens": 2000,
    "effort": "medium",
    "prompt_cache": True,           # planner calls use prompt caching (runs before 2026-10-30 did not)
    "out_dir": "runs",
}


def load_config(path: str | None) -> dict[str, Any]:
    cfg = dict(DEFAULT_CONFIG)
    if path:
        with open(path) as f:
            user = yaml.safe_load(f) or {}
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k] = {**cfg[k], **v}
            else:
                cfg[k] = v
    return cfg


def make_tasks(cfg: dict[str, Any]):
    t = cfg["tasks"]
    if t["family"] != "records":
        raise ValueError(f"unknown task family {t['family']!r}")
    fam = RecordsTaskFamily(n_docs=t["n_docs"], hops=t["hops"], seed=t["seed"],
                            orders_per_customer=t.get("orders_per_customer"))
    return fam.make(t["n_tasks"])


def run(cfg: dict[str, Any], limit: int | None = None, verbose: bool = True) -> str:
    out = os.path.join(cfg["out_dir"], cfg["name"])
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "config.yaml"), "w") as f:
        yaml.safe_dump(cfg, f, sort_keys=True)
    runs_path, calls_path = os.path.join(out, "runs.jsonl"), os.path.join(out, "calls.jsonl")
    done = set()
    if os.path.exists(runs_path):
        for r in read_jsonl(runs_path):
            done.add((r["task_id"], r["design"], r["model"], r["seed"]))
    backend = make_backend(cfg["model"], prompt_cache=bool(cfg.get("prompt_cache", True)))
    summariser = make_backend(cfg.get("summariser_model") or cfg["model"], prompt_cache=False)
    rc = RunConfig(max_steps=cfg["max_steps"], max_total_tokens=cfg["max_total_tokens"],
                   max_output_tokens=cfg["max_output_tokens"], effort=cfg.get("effort"))
    tasks = make_tasks(cfg)
    n_done = 0
    grid = [(task, docs, dname, seed) for seed in cfg["seeds"] for task, docs in tasks for dname in cfg["designs"]]
    for task, docs, dname, seed in grid:
        key = (task.task_id, dname, cfg["model"], seed)
        if key in done:
            continue
        if limit is not None and n_done >= limit:
            break
        params = dict(cfg.get("design_params", {}).get(dname, {}))
        if dname == "summarised":
            params.setdefault("summariser", summariser)
        design = DESIGNS[dname](**params)
        rec, calls = run_task(task, docs, design, backend, rc, seed=seed)
        with open(calls_path, "a") as f:
            for c in calls:
                f.write(to_json(c) + "\n")
        with open(runs_path, "a") as f:
            d = asdict(rec); d["success_ungrounded"] = rec.__dict__.get("success_ungrounded", rec.success)
            f.write(json.dumps(d, sort_keys=True) + "\n")
        n_done += 1
        if verbose:
            print(f"{task.task_id:28s} {dname:13s} seed={seed} ok={rec.success!s:5s} grounded={rec.grounded!s:5s} "
                  f"steps={rec.steps:2d} tokens={rec.total_tokens:7d} ${rec.cost_usd:.4f} stop={rec.stop}",
                  file=sys.stderr)
    return out


def regrade(run_dir: str) -> int:
    """Recompute success from stored answers with the current grader."""
    path = os.path.join(run_dir, "runs.jsonl")
    rows = read_jsonl(path)
    for r in rows:
        ok = grade(r["expected"], r["answer"])
        r["success_ungrounded"] = ok
        r["success"] = bool(ok and r["grounded"])
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return len(rows)
