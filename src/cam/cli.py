"""cam command line: gen-tasks, run, analyse, smoke."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from . import analysis, runner


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cam", description="cost-aware memory harness")
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("gen-tasks", help="print generated tasks as JSON for inspection")
    g.add_argument("--config"); g.add_argument("-n", type=int, default=3)

    r = sub.add_parser("run", help="run the design x task grid from a config")
    r.add_argument("--config", required=True); r.add_argument("--limit", type=int)
    r.add_argument("--model", help="override model id"); r.add_argument("--name", help="override run name")

    a = sub.add_parser("analyse", help="write results.md and plots for a run directory")
    a.add_argument("run_dir")

    s = sub.add_parser("smoke", help="end-to-end run on the mock backend, no API key needed")
    s.add_argument("-n", type=int, default=3)

    rg = sub.add_parser("regrade", help="re-apply the grader to runs.jsonl in place (answers are stored, so grader fixes need no re-run)")
    rg.add_argument("run_dir")

    args = p.parse_args(argv)
    if args.cmd == "regrade":
        n = runner.regrade(args.run_dir)
        print(f"regraded {n} runs")
        print(analysis.write_report(args.run_dir))
        return 0
    if args.cmd == "gen-tasks":
        cfg = runner.load_config(args.config)
        cfg["tasks"]["n_tasks"] = args.n
        for task, docs in runner.make_tasks(cfg):
            d = asdict(task); d["n_docs"] = len(docs)
            print(json.dumps(d, indent=1))
        return 0
    if args.cmd == "run":
        cfg = runner.load_config(args.config)
        if args.model:
            cfg["model"] = args.model
        if args.name:
            cfg["name"] = args.name
        out = runner.run(cfg, limit=args.limit)
        print(analysis.write_report(out))
        return 0
    if args.cmd == "analyse":
        print(analysis.write_report(args.run_dir))
        return 0
    if args.cmd == "smoke":
        cfg = runner.load_config(None)
        cfg.update({"name": "smoke", "model": "mock", "effort": None})
        cfg["tasks"]["n_tasks"] = args.n
        out = runner.run(cfg)
        print(analysis.write_report(out))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
