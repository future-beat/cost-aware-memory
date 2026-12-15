"""Retrieval over an external store: tool outputs from all but the most
recent `keep_turns` exchanges leave the context and go into a BM25 index;
before each planner call the top-k chunks for the current goal are pulled
back in. The transcript keeps the agent's own turns and a one-line stub per
removed result. Chunks default to whole tool outputs (one document each)
so a record is never cut mid-field."""
from __future__ import annotations

import re
from typing import Any

from ..schema import Span
from .base import MemoryDesign, ToolResult, stub_for


class Retrieval(MemoryDesign):
    name = "retrieval"

    def __init__(self, top_k: int = 3, chunk_chars: int = 4000, keep_turns: int = 1, **cfg: Any) -> None:
        super().__init__(top_k=top_k, chunk_chars=chunk_chars, keep_turns=keep_turns, **cfg)
        self.top_k = top_k
        self.chunk_chars = chunk_chars
        self.keep_turns = keep_turns
        self.chunks: list[tuple[str, str]] = []  # (ref, text)
        self._bm25 = None

    def observe_results(self, results: list[ToolResult]) -> None:
        super().observe_results(results)
        for r in results:
            if r.name == "note":
                continue
            text = r.output
            for i in range(0, len(text), self.chunk_chars):
                self.chunks.append((r.tool_use_id, text[i:i + self.chunk_chars]))
        self._bm25 = None

    def _retrieve(self, query: str) -> list[tuple[str, str]]:
        if not self.chunks:
            return []
        from rank_bm25 import BM25Okapi

        if self._bm25 is None:
            self._bm25 = BM25Okapi([_tok(c[1]) for c in self.chunks])
        scores = self._bm25.get_scores(_tok(query))
        order = sorted(range(len(scores)), key=lambda i: -scores[i])
        return [self.chunks[i] for i in order[: self.top_k] if scores[i] > 0]

    def build(self):
        messages, spans = [], []
        m, s = self._task_message()
        messages.append(m); spans.append(s)
        notes = []
        cutoff = max(0, len(self.turns) - self.keep_turns)
        for i, t in enumerate(self.turns):
            m, s = self._assistant_message(t)
            messages.append(m); spans.append(s)
            if t.results:
                blocks, bs = [], []
                for r in t.results:
                    if r.name == "note" or i >= cutoff:
                        notes.append(r.input.get("text", ""))
                        text = r.output
                        src = "self_note" if r.name == "note" else "tool_output"
                    else:
                        text = stub_for(r)
                        src = "stub"
                    blocks.append({"type": "tool_result", "tool_use_id": r.tool_use_id, "content": text})
                    bs.append(Span(src, len(text), ref=r.tool_use_id))
                messages.append({"role": "user", "content": blocks}); spans.extend(bs)
        # Retrieval block appended to the last user message (or the task message).
        last_text = ""
        if self.turns:
            last_text = " ".join(b.get("text", "") for b in self.turns[-1].assistant if b.get("type") == "text")
        query = f"{self.task_prompt} {' '.join(notes)} {last_text}"
        visible = {r.tool_use_id for t in self.turns[cutoff:] for r in t.results}
        hits = [h for h in self._retrieve(query) if h[0] not in visible]
        if hits:
            text = "Retrieved from stored tool outputs:\n" + "\n---\n".join(h[1] for h in hits)
            target = messages[-1]
            if target["role"] != "user":
                messages.append({"role": "user", "content": [{"type": "text", "text": text}]})
            else:
                target["content"].append({"type": "text", "text": text})
            spans.append(Span("retrieval", len(text)))
        return messages, spans


def _tok(s: str) -> list[str]:
    return re.findall(r"[a-z0-9@._-]+", s.lower())
