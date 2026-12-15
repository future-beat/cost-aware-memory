"""Summarised history: the last `keep_turns` exchanges verbatim, everything
older folded into a running summary written by a summariser model call.
The summariser's tokens are recorded as their own component so the design
is charged for its own overhead."""
from __future__ import annotations

import time
from typing import Any

from ..pricing import cost_usd
from ..schema import CallRecord, Span
from .base import MemoryDesign, block_chars

_SUMMARY_SYSTEM = (
    "You maintain a compact working summary for an agent doing a multi-step lookup task. "
    "Rewrite the summary to include every identifier, value and document id discovered so far "
    "that could matter for the task, and nothing else. Plain text, under 120 words. "
    "Do not add commentary."
)


class Summarised(MemoryDesign):
    name = "summarised"

    def __init__(self, keep_turns: int = 2, summariser=None, run_id: str = "", **cfg: Any) -> None:
        super().__init__(keep_turns=keep_turns, **cfg)
        self.keep_turns = keep_turns
        self.summariser = summariser  # a Backend; None means extractive fallback
        self.run_id = run_id
        self.summary = ""
        self.summarised_upto = 0  # number of turns folded into the summary
        self.folded_calls = 0

    def build(self):
        self._fold_if_needed()
        messages, spans = [], []
        m, s = self._task_message()
        text = self.task_prompt
        if self.summary:
            text += f"\n\nSummary of work so far [calls-folded:{self.folded_calls}]:\n{self.summary}"
            spans.append(Span("task", len(self.task_prompt)))
            spans.append(Span("summary", len(text) - len(self.task_prompt)))
            m = {"role": "user", "content": [{"type": "text", "text": text}]}
        else:
            spans.append(s)
        messages.append(m)
        for t in self.turns[self.summarised_upto:]:
            m, s = self._assistant_message(t)
            messages.append(m); spans.append(s)
            if t.results:
                blocks, bs = self._results_blocks(t, verbatim=True)
                messages.append({"role": "user", "content": blocks}); spans.extend(bs)
        return messages, spans

    def _fold_if_needed(self) -> None:
        # Only fold completed turns (those with results); keep the newest keep_turns.
        complete = [t for t in self.turns if t.results or t.n_calls() == 0]
        n_foldable = len(complete) - self.keep_turns
        if n_foldable <= self.summarised_upto:
            return
        to_fold = self.turns[self.summarised_upto:n_foldable]
        transcript = []
        for t in to_fold:
            for b in t.assistant:
                if b.get("type") == "text":
                    transcript.append(f"assistant: {b['text']}")
                elif b.get("type") == "tool_use":
                    transcript.append(f"call {b['name']}({b['input']})")
            for r in t.results:
                transcript.append(f"result: {r.output}")
        prompt = (f"Task: {self.task_prompt}\n\nCurrent summary:\n{self.summary or '(empty)'}\n\n"
                  f"New transcript to fold in:\n" + "\n".join(transcript))
        if self.summariser is None:
            self.summary = _extractive(self.summary, transcript)
        else:
            t0 = time.perf_counter()
            comp = self.summariser.complete(system=_SUMMARY_SYSTEM, messages=[{"role": "user", "content": prompt}],
                                            tools=None, max_tokens=600, effort="low")
            u = comp.usage
            self.extra_calls.append(CallRecord(
                run_id=self.run_id, step=len(self.turns), component="summariser", model=comp.model,
                input_tokens=u.input_tokens, cache_creation_input_tokens=u.cache_creation_input_tokens,
                cache_read_input_tokens=u.cache_read_input_tokens, output_tokens=u.output_tokens,
                latency_s=comp.latency_s,
                cost_usd=cost_usd(comp.model, u.input_tokens, u.output_tokens, u.cache_creation_input_tokens, u.cache_read_input_tokens),
                spans=[Span("summary", len(prompt))], stop_reason=comp.stop_reason,
            ))
            self.summary = comp.text().strip() or self.summary
        self.folded_calls += sum(t.n_calls() for t in to_fold)
        self.summarised_upto = n_foldable


def _extractive(prev: str, transcript: list[str]) -> str:
    """No-model fallback: keep lines that carry identifiers."""
    import re

    keep = [prev] if prev else []
    for line in transcript:
        for frag in re.findall(r"[A-Z]{3}-\d{4}[^\n]{0,80}", line):
            keep.append(frag.strip())
    seen, out = set(), []
    for k in keep:
        if k not in seen:
            seen.add(k); out.append(k)
    return "\n".join(out)[-1500:]
