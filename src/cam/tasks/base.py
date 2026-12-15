"""Task and tool-environment interfaces shared by all task families."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Doc:
    doc_id: str
    title: str
    text: str
    kind: str


@dataclass
class Task:
    task_id: str
    family: str
    prompt: str                 # what the agent is told
    expected: str               # normalised ground-truth answer
    chain: list[str]            # doc ids on the ground-truth path, in order
    source_doc: str             # doc that states the answer; must be cited
    seed: int
    mock_plan: list[dict[str, Any]] = field(default_factory=list)
    meta: dict[str, Any] = field(default_factory=dict)


TOOL_DEFS: list[dict[str, Any]] = [
    {
        "name": "search",
        "description": "Full-text search over the workspace. Returns up to 8 matching documents as id, title and a short snippet. Use specific identifiers (emails, order numbers, product codes) as queries.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "read",
        "description": "Read the full text of one document by id.",
        "input_schema": {
            "type": "object",
            "properties": {"doc_id": {"type": "string"}},
            "required": ["doc_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "note",
        "description": "Save a short note to yourself (a fact you will need later, with the doc id it came from). Notes persist for the whole task.",
        "input_schema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "answer",
        "description": "Give the final answer and stop. Put only the answer value in `answer` (for example `24 months`, `2026-03-04`, or a product name), no explanation. Cite the ids of the documents that support it. The answer must be grounded in a document you have read.",
        "input_schema": {
            "type": "object",
            "properties": {
                "answer": {"type": "string"},
                "citations": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["answer", "citations"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]


class ToolEnv:
    """Executes tools against a workspace and tracks what the agent has seen,
    which the citation guard and the progress metric need."""

    def __init__(self, docs: dict[str, Doc], chain: list[str]) -> None:
        from rank_bm25 import BM25Okapi

        self.docs = docs
        self.chain = chain
        self.read_ids: list[str] = []
        self.notes: list[str] = []
        self._ids = list(docs)
        self._bm25 = BM25Okapi([_tok(f"{d.title} {d.text}") for d in docs.values()])

    def progress(self) -> int:
        """How far along the ground-truth chain the agent has read, in order."""
        p = 0
        for did in self.chain:
            if did in self.read_ids:
                p += 1
            else:
                break
        return p

    def call(self, name: str, inp: dict[str, Any]) -> str:
        if name == "search":
            return self._search(str(inp.get("query", "")))
        if name == "read":
            return self._read(str(inp.get("doc_id", "")))
        if name == "note":
            text = str(inp.get("text", ""))
            self.notes.append(text)
            return f"Saved note #{len(self.notes)}."
        raise KeyError(name)

    def _search(self, query: str) -> str:
        scores = self._bm25.get_scores(_tok(query))
        ranked = sorted(range(len(scores)), key=lambda i: -scores[i])[:8]
        lines = []
        for i in ranked:
            if scores[i] <= 0:
                continue
            d = self.docs[self._ids[i]]
            lines.append(f"- {d.doc_id} | {d.title} | {d.text[:110].replace(chr(10), ' ')}...")
        return "\n".join(lines) if lines else "No matches."

    def _read(self, doc_id: str) -> str:
        d = self.docs.get(doc_id)
        if d is None:
            return f"Error: no document with id {doc_id!r}."
        self.read_ids.append(doc_id)
        return f"[{d.doc_id}] {d.title}\n{d.text}"


def _tok(s: str) -> list[str]:
    import re

    return re.findall(r"[a-z0-9@._-]+", s.lower())
