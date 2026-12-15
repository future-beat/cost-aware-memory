"""Compact task-state record: the agent's notes form a structured state block
kept next to the task; raw tool outputs survive only for the last
`keep_turns` exchanges and are stubbed before that. No extra model calls.

`force_notes` is the ablation: when documents have been read since the last
note, the design appends a one-line rule to the latest tool-result message
naming them and demanding a `note` before any other tool call. The rule's
tokens are attributed to the design under the `rule` source."""
from __future__ import annotations

from typing import Any

from ..schema import Span
from .base import MemoryDesign


class TaskState(MemoryDesign):
    name = "task_state"

    def __init__(self, keep_turns: int = 2, force_notes: bool = False, rule_wording: str = "separate", **cfg: Any) -> None:
        super().__init__(keep_turns=keep_turns, force_notes=force_notes, rule_wording=rule_wording, **cfg)
        if rule_wording not in ("separate", "same_turn"):
            raise ValueError("rule_wording must be 'separate' or 'same_turn'")
        self.keep_turns = keep_turns
        self.force_notes = force_notes
        self.rule_wording = rule_wording

    def _unnoted_reads(self) -> list[str]:
        """Doc ids read since the agent's last note, in order."""
        pending: list[str] = []
        for t in self.turns:
            for r in t.results:
                if r.name == "note":
                    pending = []
                elif r.name == "read" and not r.output.startswith("Error"):
                    pending.append(str(r.input.get("doc_id", "")))
        return pending

    def build(self):
        messages, spans = [], []
        notes = [r.input.get("text", "") for t in self.turns for r in t.results if r.name == "note"]
        text = self.task_prompt
        spans.append(Span("task", len(self.task_prompt)))
        if notes:
            state = "\n".join(f"- {n}" for n in notes)
            add = f"\n\nTask state (your notes so far):\n{state}"
            text += add
            spans.append(Span("state", len(add)))
        messages.append({"role": "user", "content": [{"type": "text", "text": text}]})
        cutoff = max(0, len(self.turns) - self.keep_turns)
        for i, t in enumerate(self.turns):
            m, s = self._assistant_message(t)
            messages.append(m); spans.append(s)
            if t.results:
                blocks, bs = self._results_blocks(t, verbatim=(i >= cutoff))
                messages.append({"role": "user", "content": blocks}); spans.extend(bs)
        if self.force_notes and messages[-1]["role"] == "user" and self.turns:
            pending = self._unnoted_reads()
            if pending:
                if self.rule_wording == "same_turn":
                    rule = (f"Rule: you have read {len(pending)} document(s) since your last note ({', '.join(pending)}). "
                            f"In this same turn, alongside your next tool call, also call `note` once with their ids and "
                            f"the identifiers and values you will need; do not spend a turn on the note alone. Raw results "
                            f"older than {self.keep_turns} exchanges are removed from view.")
                else:
                    rule = (f"Rule: you have read {len(pending)} document(s) since your last note ({', '.join(pending)}). "
                            f"Before any other tool call, save one `note` with their ids and the identifiers and values "
                            f"you will need; raw results older than {self.keep_turns} exchanges are removed from view.")
                messages[-1]["content"].append({"type": "text", "text": rule})
                spans.append(Span("rule", len(rule)))
        return messages, spans


class TaskStateForced(TaskState):
    """Ablation: task state with the forced-note rule on."""

    name = "task_state_forced"

    def __init__(self, keep_turns: int = 2, **cfg: Any) -> None:
        cfg.pop("force_notes", None)
        super().__init__(keep_turns=keep_turns, force_notes=True, **cfg)


class TaskStateForcedSameTurn(TaskStateForced):
    """Ablation: the forced-note rule worded to ask for the note in the same turn as the next call."""

    name = "task_state_forced_sameturn"

    def __init__(self, keep_turns: int = 2, **cfg: Any) -> None:
        cfg.pop("rule_wording", None)
        super().__init__(keep_turns=keep_turns, rule_wording="same_turn", **cfg)
