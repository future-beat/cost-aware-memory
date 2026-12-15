"""The planner loop. One fixed loop for every memory design: the design
decides what the model sees, the environment executes tools, the tracer
records tokens, cost, provenance spans and task progress per call."""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass
from typing import Any

from . import guard
from .llm import Backend
from .memory.base import MemoryDesign, ToolResult
from .pricing import cost_usd
from .schema import CallRecord, RunRecord, Span
from .tasks.base import TOOL_DEFS, Task, ToolEnv
from .tasks.records import grade, mock_hint

SYSTEM = (
    "You are a careful agent answering a question from a workspace of business records using tools. "
    "Work step by step: search for identifiers, then read the documents you need. Immediately after "
    "reading a document, save a `note` with its id and the identifiers and values you will need later, "
    "because earlier tool results may not stay visible. Prefer one or two tool calls per step. "
    "When you know the answer, call the `answer` tool exactly once with the answer and the ids of the "
    "documents that support it; cite only documents you actually read. Do not answer in plain text."
)


@dataclass
class RunConfig:
    max_steps: int = 25
    max_total_tokens: int = 400_000
    max_output_tokens: int = 2000
    effort: str | None = "medium"


def run_task(task: Task, docs: dict[str, Any], design: MemoryDesign, backend: Backend,
             cfg: RunConfig, seed: int = 0) -> tuple[RunRecord, list[CallRecord]]:
    run_id = f"{task.task_id}.{design.name}.{backend.model}.{seed}.{uuid.uuid4().hex[:6]}"
    env = ToolEnv(docs, task.chain)
    prompt = task.prompt + (mock_hint(task) if backend.model == "mock" else "")
    design.start(prompt)
    if hasattr(design, "run_id"):
        design.run_id = run_id
    calls: list[CallRecord] = []
    t0 = time.perf_counter()
    answer, citations, grounded, stop, error = None, [], False, "max_steps", None
    total_tokens = 0
    for step in range(1, cfg.max_steps + 1):
        messages, spans = design.build()
        spans = [Span("system", len(SYSTEM))] + spans
        calls.extend(design.extra_calls); design.extra_calls.clear()
        progress_before = env.progress()
        try:
            comp = backend.complete(system=SYSTEM, messages=messages, tools=TOOL_DEFS,
                                    max_tokens=cfg.max_output_tokens, effort=cfg.effort)
        except Exception as e:  # noqa: BLE001 - recorded, run marked as error
            stop, error = "error", f"{type(e).__name__}: {e}"
            break
        u = comp.usage
        design.observe_assistant(comp.content)
        results: list[ToolResult] = []
        answered = False
        for tu in comp.tool_uses():
            name, inp, tid = tu["name"], tu.get("input") or {}, tu["id"]
            if name == "answer":
                answer = str(inp.get("answer", ""))
                citations = [str(c) for c in (inp.get("citations") or [])]
                answered = True
                results.append(ToolResult(tid, name, inp, "Answer recorded."))
                continue
            try:
                out = env.call(name, inp)
            except KeyError:
                out = f"Error: unknown tool {name!r}."
            results.append(ToolResult(tid, name, inp, out))
        design.observe_results(results)
        rec = CallRecord(
            run_id=run_id, step=step, component="planner", model=comp.model,
            input_tokens=u.input_tokens, cache_creation_input_tokens=u.cache_creation_input_tokens,
            cache_read_input_tokens=u.cache_read_input_tokens, output_tokens=u.output_tokens,
            latency_s=comp.latency_s,
            cost_usd=cost_usd(comp.model, u.input_tokens, u.output_tokens, u.cache_creation_input_tokens, u.cache_read_input_tokens),
            spans=spans, stop_reason=comp.stop_reason, progress_delta=env.progress() - progress_before,
        )
        calls.append(rec)
        total_tokens = sum(c.total_tokens for c in calls)
        if comp.stop_reason == "refusal":
            stop = "refusal"; break
        if answered:
            stop = "answered"; break
        if not comp.tool_uses():
            stop = "no_answer"; break
        if total_tokens > cfg.max_total_tokens:
            stop = "budget"; break
    calls.extend(design.extra_calls); design.extra_calls.clear()
    success = grade(task.expected, answer)
    guard_reason = "no answer"
    if answer is not None:
        g = guard.check(citations, env.read_ids, task.source_doc)
        grounded, guard_reason = g.grounded, g.reason
    by_src: dict[str, float] = {}
    by_comp: dict[str, float] = {}
    for c in calls:
        for k, v in c.span_token_estimate().items():
            by_src[k] = by_src.get(k, 0.0) + v
        by_comp[c.component] = by_comp.get(c.component, 0.0) + c.cost_usd
    run = RunRecord(
        run_id=run_id, task_id=task.task_id, task_family=task.family, design=design.name,
        model=backend.model, seed=seed, success=success and grounded, grounded=grounded,
        answer=answer, expected=task.expected, steps=len([c for c in calls if c.component == "planner"]),
        calls=len(calls), prompt_tokens=sum(c.prompt_tokens for c in calls),
        output_tokens=sum(c.output_tokens for c in calls), total_tokens=sum(c.total_tokens for c in calls),
        cost_usd=sum(c.cost_usd for c in calls), wall_s=time.perf_counter() - t0, stop=stop,
        tokens_by_source=by_src, cost_by_component=by_comp, error=error,
        citations=citations, guard_reason=guard_reason, read_ids=list(env.read_ids),
    )
    run.__dict__["success_ungrounded"] = success  # kept for analysis; not a dataclass field
    return run, calls
