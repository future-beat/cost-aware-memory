"""Model backends behind one interface.

AnthropicBackend wraps the official SDK. MockBackend is a scripted oracle for
tests and smoke runs: it solves synthetic tasks by following the hop chain,
so the whole pipeline runs with no API key and no spend.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class Usage:
    input_tokens: int = 0
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class Completion:
    """Normalised model reply: content blocks as plain dicts, usage, timing."""

    content: list[dict[str, Any]]
    stop_reason: str
    usage: Usage
    latency_s: float
    model: str

    def text(self) -> str:
        return "".join(b.get("text", "") for b in self.content if b.get("type") == "text")

    def tool_uses(self) -> list[dict[str, Any]]:
        return [b for b in self.content if b.get("type") == "tool_use"]


class Backend(Protocol):
    model: str

    def complete(
        self,
        *,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None,
        max_tokens: int,
        effort: str | None,
    ) -> Completion: ...


def estimate_tokens(text: str) -> int:
    """Rough token estimate for the mock backend only (about 4 chars per token)."""
    return max(1, len(text) // 4)


class AnthropicBackend:
    """Official SDK. Adaptive thinking is the default on current models, so the
    thinking parameter is omitted; depth is controlled with output_config.effort.
    Forced tool_choice is not sent (rejected on Claude 5.5 models); the system
    prompt instructs the model to finish with the `answer` tool.
    """

    def __init__(self, model: str, timeout_s: float = 600.0, max_retries: int = 3, prompt_cache: bool = True) -> None:
        import os

        import anthropic

        self.model = model
        # Prompt caching (https://platform.claude.com/docs/en/build-with-claude/prompt-caching):
        # the request carries a top-level automatic breakpoint, which the API moves to the
        # last cacheable block, plus an explicit breakpoint on the system prompt so that
        # tools + system (about 1.1k tokens, above the 512-token minimum on Sonnet 5.5 and
        # Opus 5.5) are served from cache even when a design rewrites the first message
        # every call. Cache reads and writes are returned in usage and priced by
        # cam.pricing, so dollars change while token counts do not. Off for calls whose
        # prefix never repeats (the summariser): a cache write there is pure overhead.
        self.prompt_cache = prompt_cache
        # Claude Code cloud environments reserve the name ANTHROPIC_API_KEY and
        # drop it, so the harness reads CAM_ANTHROPIC_API_KEY first.
        key = os.environ.get("CAM_ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("set CAM_ANTHROPIC_API_KEY (or ANTHROPIC_API_KEY) in the environment")
        self._client = anthropic.Anthropic(api_key=key, timeout=timeout_s, max_retries=max_retries)

    def complete(self, *, system, messages, tools, max_tokens, effort) -> Completion:
        kwargs: dict[str, Any] = dict(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        )
        if self.prompt_cache:
            kwargs["system"] = [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
            kwargs["cache_control"] = {"type": "ephemeral"}
        if tools:
            kwargs["tools"] = tools
        if effort:
            kwargs["output_config"] = {"effort": effort}
        t0 = time.perf_counter()
        resp = self._client.messages.create(**kwargs)
        latency = time.perf_counter() - t0
        content: list[dict[str, Any]] = []
        for b in resp.content:
            if b.type == "text":
                content.append({"type": "text", "text": b.text})
            elif b.type == "tool_use":
                content.append({"type": "tool_use", "id": b.id, "name": b.name, "input": b.input})
            elif b.type == "thinking":
                # Pass thinking blocks back unchanged on the same model.
                d = b.model_dump()
                content.append(d)
            else:
                content.append(b.model_dump())
        u = resp.usage
        usage = Usage(
            input_tokens=u.input_tokens or 0,
            cache_creation_input_tokens=getattr(u, "cache_creation_input_tokens", 0) or 0,
            cache_read_input_tokens=getattr(u, "cache_read_input_tokens", 0) or 0,
            output_tokens=u.output_tokens or 0,
        )
        return Completion(content=content, stop_reason=resp.stop_reason or "end_turn",
                          usage=usage, latency_s=latency, model=self.model)

    def count_tokens(self, *, system: str, messages: list[dict[str, Any]], tools=None) -> int:
        kwargs: dict[str, Any] = dict(model=self.model, system=system, messages=messages)
        if tools:
            kwargs["tools"] = tools
        return self._client.messages.count_tokens(**kwargs).input_tokens


@dataclass
class MockBackend:
    """Scripted oracle. Reads the hidden hop chain from the task statement's
    mock hint (only present when tasks are generated with include_mock_hint)
    and issues the tool calls a competent agent would. Deterministic.

    Behaviour knobs let tests exercise failure paths.
    """

    model: str = "mock"
    fail_after_steps: int | None = None
    counter: int = 0
    _plans: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    def complete(self, *, system, messages, tools, max_tokens, effort) -> Completion:
        prompt_chars = len(system) + sum(len(json.dumps(m, default=str)) for m in messages)
        task_text = _first_user_text(messages)
        plan = self._plan_for(task_text)
        done_calls = _count_tool_calls(messages)
        self.counter += 1
        if self.fail_after_steps is not None and done_calls >= self.fail_after_steps:
            content = [{"type": "text", "text": "I am stuck."}]
            stop = "end_turn"
        elif done_calls < len(plan):
            step = plan[done_calls]
            content = [
                {"type": "text", "text": f"Next: {step['name']}."},
                {"type": "tool_use", "id": f"toolu_mock_{self.counter}", "name": step["name"], "input": step["input"]},
            ]
            stop = "tool_use"
        else:
            content = [{"type": "text", "text": "Done."}]
            stop = "end_turn"
        out_chars = sum(len(json.dumps(b)) for b in content)
        usage = Usage(input_tokens=estimate_tokens(" " * prompt_chars), output_tokens=estimate_tokens(" " * out_chars))
        return Completion(content=content, stop_reason=stop, usage=usage, latency_s=0.0, model=self.model)

    def _plan_for(self, task_text: str) -> list[dict[str, Any]]:
        m = re.search(r"<mock-plan>(.*?)</mock-plan>", task_text, re.S)
        if not m:
            return []
        return json.loads(m.group(1))


def _first_user_text(messages: list[dict[str, Any]]) -> str:
    for m in messages:
        if m.get("role") == "user":
            c = m.get("content")
            if isinstance(c, str):
                return c
            if isinstance(c, list):
                return " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return ""


def _count_tool_calls(messages: list[dict[str, Any]]) -> int:
    n = 0
    for m in messages:
        if m.get("role") != "assistant":
            continue
        c = m.get("content")
        if isinstance(c, list):
            n += sum(1 for b in c if isinstance(b, dict) and b.get("type") == "tool_use")
    # A design that folds earlier turns away leaves one marker with the number
    # of calls no longer visible; the oracle adds it to the visible count.
    folded = 0
    for m in messages:
        c = m.get("content")
        texts = [c] if isinstance(c, str) else [b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"]
        for t in texts:
            mm = re.search(r"\[calls-folded:(\d+)\]", t)
            if mm:
                folded = max(folded, int(mm.group(1)))
    return n + folded


def make_backend(model: str, prompt_cache: bool = True) -> Backend:
    if model == "mock":
        return MockBackend()
    return AnthropicBackend(model, prompt_cache=prompt_cache)
