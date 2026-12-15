"""Per-token prices, USD per million tokens. First-party Claude API list prices,
checked 2026-12-15 against the pricing page. Cache reads are ~0.1x input
unless listed; cache writes are 1.25x input (5-minute TTL).

Keep this table in sync with https://platform.claude.com/docs pricing before
reporting dollar figures in a paper; token counts are the primary metric.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    input: float
    output: float
    cache_read: float
    cache_write: float


def _p(inp: float, out: float, cache_read: float | None = None) -> Price:
    return Price(
        input=inp,
        output=out,
        cache_read=cache_read if cache_read is not None else inp * 0.1,
        cache_write=inp * 1.25,
    )


PRICES: dict[str, Price] = {
    "claude-fable-5-1": _p(10.0, 50.0, cache_read=0.25),
    "claude-fable-5": _p(10.0, 50.0),
    "claude-opus-5-5": _p(4.0, 20.0, cache_read=0.20),
    "claude-opus-5": _p(5.0, 25.0),
    "claude-opus-4-8": _p(5.0, 25.0),
    "claude-opus-4-7": _p(5.0, 25.0),
    "claude-opus-4-6": _p(5.0, 25.0),
    "claude-sonnet-5-5": _p(2.0, 10.0, cache_read=0.10),
    "claude-sonnet-5": _p(2.0, 10.0),
    "claude-sonnet-4-6": _p(3.0, 15.0),
    "claude-haiku-5-5": _p(0.10, 0.50),
    "claude-haiku-4-5": _p(1.0, 5.0),
    "mock": _p(1.0, 5.0),
}


def cost_usd(
    model: str,
    input_tokens: int,
    output_tokens: int,
    cache_creation_input_tokens: int = 0,
    cache_read_input_tokens: int = 0,
) -> float:
    p = PRICES.get(model)
    if p is None:
        raise KeyError(f"no price for model {model!r}; add it to cam.pricing.PRICES")
    m = 1_000_000
    return (
        input_tokens * p.input
        + cache_creation_input_tokens * p.cache_write
        + cache_read_input_tokens * p.cache_read
        + output_tokens * p.output
    ) / m
