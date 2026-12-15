"""Classify every unsuccessful run, splitting the citation-guard rejections.

For each run that did not succeed, from runs.jsonl (answer, citations,
read_ids, guard_reason, stop) and the task's source document (regenerated
deterministically from the run directory's config.yaml, no API call):

  no answer        the step cap was reached without an answer
  wrong value      the answer does not match ground truth
  guard rejection of a correct value, split three ways:
    source never opened   the document stating the answer is not in read_ids
    source opened, extra  the source document was read, and at least one
                          other cited document was never read
    source not cited      every citation was read, the source is missing
                          from the citations

    python scripts/failure_split.py

writes docs/research/preprint-2026-12/failure_split.md and failure_split.json.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter, defaultdict

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from cam.runner import make_tasks  # noqa: E402

from grids import LABELS, RESEARCH, load_runs, write  # noqa: E402

CLASSES = ["source never opened", "source opened, extra unread citation", "source not cited", "wrong value", "no answer"]

# Rows of the paper's failure table: label -> run directories
ROWS = [
    ("Sonnet, 4-hop workload", ["pilot-h4-sonnet"]),
    ("Sonnet, 6-hop workload (2 seeds)", ["pilot-long-sonnet", "pilot-long-sonnet-s1"]),
    ("Opus, 4-hop workload", ["confirm-opus-h4"]),
    ("Opus, 6-hop workload", ["confirm-opus-long"]),
    ("Sonnet, same-turn rule (3 grids)", ["ablation-forced-sameturn-h4", "ablation-forced-sameturn-long", "ablation-forced-sameturn-long-s1"]),
    ("Sonnet, separate-turn rule (2 grids)", ["ablation-forced-h4", "ablation-forced-long"]),
]


def source_docs(run_dir: str) -> dict[str, str]:
    with open(os.path.join(RESEARCH, run_dir, "config.yaml")) as f:
        cfg = yaml.safe_load(f)
    return {task.task_id: task.source_doc for task, _ in make_tasks(cfg)}


def classify(r: dict, source: str) -> str:
    if r["answer"] is None:
        return "no answer"
    if not r["success_ungrounded"]:
        return "wrong value"
    cited = [c.strip() for c in r["citations"] if c and c.strip()]
    unread = [c for c in cited if c not in r["read_ids"]]
    if source not in r["read_ids"]:
        return "source never opened"
    if unread:
        return "source opened, extra unread citation"
    assert source not in cited, r["run_id"]
    return "source not cited"


def main() -> None:
    out, detail = [], []
    for label, dirs in ROWS:
        counts: dict[str, Counter] = defaultdict(Counter)
        n = 0
        for d in dirs:
            src = source_docs(d)
            for r in load_runs(d):
                n += 1
                if r["success"]:
                    continue
                c = classify(r, src[r["task_id"]])
                counts[r["design"]][c] += 1
                detail.append({"grid": label, "run_dir": d, "task_id": r["task_id"], "design": r["design"], "class": c,
                               "source_doc": src[r["task_id"]], "source_read": src[r["task_id"]] in r["read_ids"],
                               "citations": r["citations"], "unread_citations": [x for x in r["citations"] if x not in r["read_ids"]],
                               "guard_reason": r["guard_reason"], "stop": r["stop"]})
        out.append({"grid": label, "runs": n, "by_design": {d: dict(c) for d, c in counts.items()}})

    md = ["# Failure split", "", "Every unsuccessful run, classified by `scripts/failure_split.py`.", "",
          "| grid | runs | design | " + " | ".join(CLASSES) + " |", "|---|---|---|" + "---|" * len(CLASSES)]
    total = Counter()
    for row in out:
        if not row["by_design"]:
            md.append(f"| {row['grid']} | {row['runs']} | (no failures) | " + " | ".join(["0"] * len(CLASSES)) + " |")
        for design, c in row["by_design"].items():
            md.append(f"| {row['grid']} | {row['runs']} | {LABELS[design]} | " + " | ".join(str(c.get(k, 0)) for k in CLASSES) + " |")
            total.update(c)
    md += ["| all | | | " + " | ".join(str(total.get(k, 0)) for k in CLASSES) + " |", "",
           "## Guard rejections, one line each", "", "| grid | task | design | class | source | unread citations |", "|---|---|---|---|---|---|"]
    for x in detail:
        if x["class"] in CLASSES[:3]:
            md.append(f"| {x['grid']} | {x['task_id']} | {LABELS[x['design']]} | {x['class']} | {x['source_doc']} | {', '.join(x['unread_citations']) or 'none'} |")
    write("failure_split.json", json.dumps({"rows": out, "detail": detail}, indent=1, sort_keys=True) + "\n")
    print(open(write("failure_split.md", "\n".join(md) + "\n")).read())


if __name__ == "__main__":
    main()
