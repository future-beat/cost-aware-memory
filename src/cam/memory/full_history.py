"""Baseline: the whole transcript, every call."""
from __future__ import annotations

from .base import MemoryDesign


class FullHistory(MemoryDesign):
    name = "full_history"

    def build(self):
        messages, spans = [], []
        m, s = self._task_message()
        messages.append(m); spans.append(s)
        for t in self.turns:
            m, s = self._assistant_message(t)
            messages.append(m); spans.append(s)
            if t.results:
                blocks, bs = self._results_blocks(t, verbatim=True)
                messages.append({"role": "user", "content": blocks}); spans.extend(bs)
        return messages, spans
