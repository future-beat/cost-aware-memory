"""Trace records. One CallRecord per model call, one RunRecord per task run.

Every span of context sent to the model carries a provenance label so that
cost can be attributed to the memory operation that put it there (RQ2).
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable, Literal

Source = Literal[
    "system",       # system prompt
    "task",         # the task statement
    "assistant",    # the agent's own earlier replies and tool calls
    "tool_output",  # raw tool results kept verbatim
    "self_note",    # notes the agent wrote to itself
    "summary",      # LLM-written summary replacing older history
    "retrieval",    # chunks pulled back from an external store
    "state",        # compact task-state record
    "stub",         # placeholder left where content was removed
    "rule",         # a per-turn instruction the design injects (forced-note ablation)
]

SOURCES: tuple[str, ...] = Source.__args__  # type: ignore[attr-defined]


@dataclass
class Span:
    """A contiguous piece of context with a provenance label."""

    source: str
    chars: int
    ref: str | None = None  # e.g. tool_use id, doc id, note id

    def __post_init__(self) -> None:
        if self.source not in SOURCES:
            raise ValueError(f"unknown span source {self.source!r}")


@dataclass
class CallRecord:
    """One model call and what it cost."""

    run_id: str
    step: int
    component: str  # "planner" | "summariser" | "grader" | ...
    model: str
    input_tokens: int
    cache_creation_input_tokens: int
    cache_read_input_tokens: int
    output_tokens: int
    latency_s: float
    cost_usd: float
    spans: list[Span] = field(default_factory=list)
    stop_reason: str | None = None
    progress_delta: int = 0  # change in task progress attributable to this call
    ts: float = field(default_factory=time.time)

    @property
    def prompt_tokens(self) -> int:
        return self.input_tokens + self.cache_creation_input_tokens + self.cache_read_input_tokens

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.output_tokens

    def span_token_estimate(self) -> dict[str, float]:
        """Apportion prompt tokens to span sources in proportion to characters.

        An estimate, labelled as such: exact per-span counts need one
        count_tokens call per span, which the runner can enable separately.
        """
        total_chars = sum(s.chars for s in self.spans) or 1
        out: dict[str, float] = {}
        for s in self.spans:
            out[s.source] = out.get(s.source, 0.0) + self.prompt_tokens * s.chars / total_chars
        return out


@dataclass
class RunRecord:
    """One (task, design, seed) run."""

    run_id: str
    task_id: str
    task_family: str
    design: str
    model: str
    seed: int
    success: bool
    grounded: bool  # citation guard passed
    answer: str | None
    expected: str
    steps: int
    calls: int
    prompt_tokens: int
    output_tokens: int
    total_tokens: int
    cost_usd: float
    wall_s: float
    stop: str  # "answered" | "budget" | "max_steps" | "error" | "refusal"
    citations: list[str] = field(default_factory=list)
    guard_reason: str = ""
    read_ids: list[str] = field(default_factory=list)
    tokens_by_source: dict[str, float] = field(default_factory=dict)
    cost_by_component: dict[str, float] = field(default_factory=dict)
    error: str | None = None
    ts: float = field(default_factory=time.time)


def to_json(obj: Any) -> str:
    return json.dumps(asdict(obj), sort_keys=True)


def write_jsonl(path: str, records: Iterable[Any]) -> None:
    with open(path, "a", encoding="utf-8") as f:
        for r in records:
            f.write(to_json(r) + "\n")


def read_jsonl(path: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out
