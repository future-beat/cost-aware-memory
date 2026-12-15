"""Shared loaders for the preprint analyses. Every number these scripts print is
computed from docs/research/*/runs.jsonl and calls.jsonl.gz; nothing calls the API.

A "grid" here is the unit a table row is computed over: one design on one
workload and model, possibly pooled over two run directories (the two seeds of
the 6-hop workload).
"""
from __future__ import annotations

import gzip
import json
import os
from typing import Any

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RESEARCH = os.path.join(ROOT, "docs", "research")
OUT = os.path.join(RESEARCH, "preprint-2026-12")

# name -> (run directories, config files that regenerate the tasks)
GRIDS: dict[str, dict[str, Any]] = {
    "sonnet-4hop": {"dirs": ["pilot-h4-sonnet"], "label": "Sonnet 5.5, 4-hop workload"},
    "sonnet-6hop": {"dirs": ["pilot-long-sonnet", "pilot-long-sonnet-s1"], "label": "Sonnet 5.5, 6-hop workload (2 seeds)"},
    "sonnet-6hop-s0": {"dirs": ["pilot-long-sonnet"], "label": "Sonnet 5.5, 6-hop workload, seed 0"},
    "sonnet-4hop-first10": {"dirs": ["pilot-h4-sonnet"], "tasks_from": "confirm-opus-h4",
                            "label": "Sonnet 5.5, 4-hop workload, the 10 tasks also run on Opus"},
    "sonnet-6hop-first10": {"dirs": ["pilot-long-sonnet"], "tasks_from": "confirm-opus-long",
                            "label": "Sonnet 5.5, 6-hop workload, the 10 tasks also run on Opus"},
    "opus-4hop": {"dirs": ["confirm-opus-h4"], "label": "Opus 5.5, 4-hop workload, first 10 tasks"},
    "opus-6hop": {"dirs": ["confirm-opus-long"], "label": "Opus 5.5, 6-hop workload, first 10 tasks of seed 0"},
    "forced-sep-4hop": {"dirs": ["ablation-forced-h4"], "label": "Sonnet 5.5, 4-hop, separate-turn rule"},
    "forced-sep-6hop-s0": {"dirs": ["ablation-forced-long"], "label": "Sonnet 5.5, 6-hop seed 0, separate-turn rule"},
    "forced-same-4hop": {"dirs": ["ablation-forced-sameturn-h4"], "label": "Sonnet 5.5, 4-hop, same-turn rule"},
    "forced-same-6hop": {"dirs": ["ablation-forced-sameturn-long", "ablation-forced-sameturn-long-s1"],
                         "label": "Sonnet 5.5, 6-hop (2 seeds), same-turn rule"},
    "forced-same-6hop-s0": {"dirs": ["ablation-forced-sameturn-long"], "label": "Sonnet 5.5, 6-hop seed 0, same-turn rule"},
}

DESIGNS = ["full_history", "summarised", "retrieval", "task_state"]
LABELS = {
    "full_history": "full history", "summarised": "summarised", "retrieval": "retrieval",
    "task_state": "task state", "task_state_forced": "forced, separate turn",
    "task_state_forced_sameturn": "forced, same turn",
}


def load_runs(run_dir: str) -> list[dict[str, Any]]:
    with open(os.path.join(RESEARCH, run_dir, "runs.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def load_calls(run_dir: str) -> list[dict[str, Any]]:
    with gzip.open(os.path.join(RESEARCH, run_dir, "calls.jsonl.gz"), "rt") as f:
        return [json.loads(line) for line in f if line.strip()]


def grid_runs(grid: str) -> list[dict[str, Any]]:
    out = []
    keep = None
    if GRIDS[grid].get("tasks_from"):
        keep = {r["task_id"] for r in load_runs(GRIDS[grid]["tasks_from"])}
    for d in GRIDS[grid]["dirs"]:
        for r in load_runs(d):
            if keep is not None and r["task_id"] not in keep:
                continue
            r["run_dir"] = d
            out.append(r)
    return out


def by_design(runs: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for r in runs:
        out.setdefault(r["design"], []).append(r)
    return out


def write(name: str, text: str) -> str:
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w") as f:
        f.write(text)
    return path
