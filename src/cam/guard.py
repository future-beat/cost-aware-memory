"""Citation guard: an answer counts as grounded only if every cited document
was actually read during the run and the document stating the answer is
among the citations. Cheaper never gets to mean less faithful."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GuardResult:
    grounded: bool
    reason: str


def check(citations: list[str], read_ids: list[str], source_doc: str) -> GuardResult:
    cited = [c.strip() for c in citations if c and c.strip()]
    if not cited:
        return GuardResult(False, "no citations")
    unread = [c for c in cited if c not in read_ids]
    if unread:
        return GuardResult(False, f"cited but never read: {unread}")
    if source_doc not in cited:
        return GuardResult(False, f"source document {source_doc} not cited")
    return GuardResult(True, "ok")
