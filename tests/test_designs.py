import pytest

from cam.agent import RunConfig, run_task
from cam.llm import MockBackend
from cam.memory import DESIGNS
from cam.tasks.records import RecordsTaskFamily


@pytest.mark.parametrize("dname", list(DESIGNS))
def test_each_design_solves_mock_task_and_is_grounded(dname):
    task, docs = RecordsTaskFamily(n_docs=120, hops=4, seed=5).make(1)[0]
    design = DESIGNS[dname]()
    rec, calls = run_task(task, docs, design, MockBackend(), RunConfig(effort=None))
    assert rec.stop == "answered", rec
    assert rec.success and rec.grounded
    assert rec.steps == len(task.mock_plan)
    assert rec.total_tokens > 0 and rec.cost_usd > 0
    assert abs(sum(rec.tokens_by_source.values()) - rec.prompt_tokens) < 1e-6


def test_compressing_designs_send_fewer_prompt_tokens_than_full_history():
    task, docs = RecordsTaskFamily(n_docs=120, hops=4, seed=6).make(1)[0]
    base, _ = run_task(task, docs, DESIGNS["full_history"](), MockBackend(), RunConfig(effort=None))
    for d in ("retrieval", "task_state", "summarised"):
        rec, _ = run_task(task, docs, DESIGNS[d](), MockBackend(), RunConfig(effort=None))
        assert rec.prompt_tokens < base.prompt_tokens, (d, rec.prompt_tokens, base.prompt_tokens)


def test_messages_alternate_roles_and_results_follow_their_tool_uses():
    task, docs = RecordsTaskFamily(n_docs=120, hops=4, seed=7).make(1)[0]
    for dname in DESIGNS:
        design = DESIGNS[dname]()
        backend = MockBackend()
        captured = []
        orig = backend.complete

        def spy(**kw):
            captured.append(kw["messages"])
            return orig(**kw)

        backend.complete = spy  # type: ignore[method-assign]
        run_task(task, docs, design, backend, RunConfig(effort=None))
        for msgs in captured:
            assert msgs[0]["role"] == "user"
            for a, b in zip(msgs, msgs[1:]):
                assert a["role"] != b["role"], dname
            for a, b in zip(msgs, msgs[1:]):
                if b["role"] == "user" and isinstance(b["content"], list):
                    ids = {blk["tool_use_id"] for blk in b["content"] if blk.get("type") == "tool_result"}
                    if ids:
                        prev_ids = {blk["id"] for blk in a["content"] if blk.get("type") == "tool_use"}
                        assert ids <= prev_ids, dname


def test_failure_paths_are_recorded():
    task, docs = RecordsTaskFamily(n_docs=120, hops=4, seed=8).make(1)[0]
    rec, _ = run_task(task, docs, DESIGNS["full_history"](), MockBackend(fail_after_steps=2), RunConfig(effort=None))
    assert rec.stop == "no_answer" and not rec.success
    rec, _ = run_task(task, docs, DESIGNS["full_history"](), MockBackend(), RunConfig(max_steps=3, effort=None))
    assert rec.stop == "max_steps" and not rec.success


def test_forced_note_rule_appears_after_unnoted_reads_and_clears_after_a_note():
    from cam.memory.base import ToolResult
    from cam.memory.task_state import TaskStateForced

    d = TaskStateForced()
    d.start("task")
    d.observe_assistant([{"type": "tool_use", "id": "t1", "name": "read", "input": {"doc_id": "CUS-3000"}}])
    d.observe_results([ToolResult("t1", "read", {"doc_id": "CUS-3000"}, "[CUS-3000] text")])
    msgs, spans = d.build()
    rule = [b for b in msgs[-1]["content"] if b.get("type") == "text"]
    assert rule and "CUS-3000" in rule[0]["text"] and any(s.source == "rule" for s in spans)
    d.observe_assistant([{"type": "tool_use", "id": "t2", "name": "note", "input": {"text": "customer CUS-3000"}}])
    d.observe_results([ToolResult("t2", "note", {"text": "customer CUS-3000"}, "Saved note #1.")])
    msgs, spans = d.build()
    assert not [b for b in msgs[-1]["content"] if b.get("type") == "text"] and not any(s.source == "rule" for s in spans)
    assert DESIGNS["task_state_forced"]().describe()["force_notes"] is True
    e = DESIGNS["task_state_forced_sameturn"]()
    e.start("task")
    e.observe_assistant([{"type": "tool_use", "id": "t1", "name": "read", "input": {"doc_id": "CUS-3000"}}])
    e.observe_results([ToolResult("t1", "read", {"doc_id": "CUS-3000"}, "[CUS-3000] text")])
    msgs, _ = e.build()
    text = [b for b in msgs[-1]["content"] if b.get("type") == "text"][0]["text"]
    assert "same turn" in text and "CUS-3000" in text and e.describe()["rule_wording"] == "same_turn"
