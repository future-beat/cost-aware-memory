"""The Anthropic backend sends prompt-caching breakpoints on planner calls and none when disabled."""
import types

import pytest

from cam.llm import AnthropicBackend, make_backend


class _FakeMessages:
    def __init__(self):
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        usage = types.SimpleNamespace(input_tokens=10, cache_creation_input_tokens=0, cache_read_input_tokens=0, output_tokens=1)
        block = types.SimpleNamespace(type="text", text="ok")
        return types.SimpleNamespace(content=[block], usage=usage, stop_reason="end_turn")


def _backend(monkeypatch, prompt_cache):
    monkeypatch.setenv("CAM_ANTHROPIC_API_KEY", "test-key-not-real")
    b = AnthropicBackend("claude-sonnet-5-5", prompt_cache=prompt_cache)
    fake = _FakeMessages()
    b._client = types.SimpleNamespace(messages=fake)
    return b, fake


@pytest.mark.parametrize("prompt_cache", [True, False])
def test_cache_breakpoints_follow_the_flag(monkeypatch, prompt_cache):
    b, fake = _backend(monkeypatch, prompt_cache)
    b.complete(system="SYS", messages=[{"role": "user", "content": "hi"}], tools=[{"name": "t", "input_schema": {"type": "object"}}], max_tokens=5, effort="low")
    k = fake.kwargs
    if prompt_cache:
        assert k["cache_control"] == {"type": "ephemeral"}
        assert k["system"] == [{"type": "text", "text": "SYS", "cache_control": {"type": "ephemeral"}}]
    else:
        assert "cache_control" not in k and k["system"] == "SYS"
    assert k["tools"][0]["name"] == "t" and k["output_config"] == {"effort": "low"}


def test_make_backend_passes_the_flag(monkeypatch):
    monkeypatch.setenv("CAM_ANTHROPIC_API_KEY", "test-key-not-real")
    assert make_backend("claude-sonnet-5-5").prompt_cache is True
    assert make_backend("claude-sonnet-5-5", prompt_cache=False).prompt_cache is False
    assert make_backend("mock").model == "mock"
