"""Memory design interface.

A design owns the event log of a run and decides what the planner sees on
each call. build() returns the messages list and a parallel list of Spans
describing where every character of it came from.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from ..schema import Span


@dataclass
class ToolResult:
    tool_use_id: str
    name: str
    input: dict[str, Any]
    output: str


@dataclass
class Turn:
    assistant: list[dict[str, Any]]            # content blocks the model produced
    results: list[ToolResult] = field(default_factory=list)

    def n_calls(self) -> int:
        return sum(1 for b in self.assistant if b.get("type") == "tool_use")


def stub_for(r: "ToolResult") -> str:
    arg = next(iter(r.input.values()), "") if r.input else ""
    return (f"(result of {r.name}({str(arg)[:40]}) is no longer shown: {len(r.output)} chars. "
            f"Facts you need from it must be in your notes or re-read.)")


def block_chars(blocks: list[dict[str, Any]]) -> int:
    return len(json.dumps(blocks, default=str))


class MemoryDesign:
    name = "base"

    def __init__(self, **cfg: Any) -> None:
        self.cfg = cfg
        self.task_prompt = ""
        self.turns: list[Turn] = []
        self.extra_calls: list[Any] = []  # CallRecords for summariser etc., drained by the agent

    def start(self, task_prompt: str) -> None:
        self.task_prompt = task_prompt
        self.turns = []

    def observe_assistant(self, content: list[dict[str, Any]]) -> None:
        self.turns.append(Turn(assistant=content))

    def observe_results(self, results: list[ToolResult]) -> None:
        self.turns[-1].results = results

    def calls_so_far(self) -> int:
        return sum(t.n_calls() for t in self.turns)

    # Shared renderers -----------------------------------------------------
    def _task_message(self) -> tuple[dict[str, Any], Span]:
        m = {"role": "user", "content": [{"type": "text", "text": self.task_prompt}]}
        return m, Span("task", len(self.task_prompt))

    def _assistant_message(self, turn: Turn) -> tuple[dict[str, Any], Span]:
        m = {"role": "assistant", "content": turn.assistant}
        return m, Span("assistant", block_chars(turn.assistant))

    def _results_blocks(self, turn: Turn, verbatim: bool = True, stub_text: str | None = None) -> tuple[list[dict[str, Any]], list[Span]]:
        blocks, spans = [], []
        for r in turn.results:
            if verbatim:
                text = r.output
                src = "self_note" if r.name == "note" else "tool_output"
            else:
                text = stub_text or stub_for(r)
                src = "stub"
            blocks.append({"type": "tool_result", "tool_use_id": r.tool_use_id, "content": text})
            spans.append(Span(src, len(text), ref=r.tool_use_id))
        return blocks, spans

    def build(self) -> tuple[list[dict[str, Any]], list[Span]]:
        raise NotImplementedError

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, **self.cfg}
