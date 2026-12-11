"""Demonstration-only helper for comparing input/output token usage."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TokenUsage:
    input_tokens: int
    output_tokens: int

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


def reduction_percent(baseline: int, optimized: int) -> float:
    """Return reduction percentage; baseline must be positive."""
    if baseline <= 0:
        raise ValueError("baseline must be greater than zero")
    return ((baseline - optimized) / baseline) * 100
