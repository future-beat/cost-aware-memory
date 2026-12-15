import os

from cam import analysis, runner


def test_smoke_pipeline_writes_report(tmp_path):
    cfg = runner.load_config(None)
    cfg.update({"name": "t", "model": "mock", "effort": None, "out_dir": str(tmp_path)})
    cfg["tasks"].update({"n_tasks": 2, "n_docs": 100})
    out = runner.run(cfg, verbose=False)
    assert os.path.exists(os.path.join(out, "runs.jsonl"))
    # resume: nothing new to do
    runner.run(cfg, verbose=False)
    runs = analysis.read_jsonl(os.path.join(out, "runs.jsonl"))
    assert len(runs) == 2 * 4
    md = analysis.write_report(out)
    assert os.path.exists(md) and os.path.exists(os.path.join(out, "success_vs_budget.png"))
    rows = analysis.summary_table(runs)
    assert all(r["success"] == 1.0 for r in rows)
