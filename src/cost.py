"""
Checkpoint 6 — Basic cost / token awareness

Token istifadəsini və təxmini dəyəri loqlayır.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from src.config import Settings

logger = logging.getLogger(__name__)


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    @property
    def estimated_cost_usd(self) -> float:
        """Varsayılan qiymətlərlə təxmini dəyər (gpt-4o-mini)."""
        return estimate_cost(
            self.prompt_tokens,
            self.completion_tokens,
            input_price_per_1m=0.15,
            output_price_per_1m=0.60,
        )


def estimate_cost(
    prompt_tokens: int,
    completion_tokens: int,
    *,
    input_price_per_1m: float,
    output_price_per_1m: float,
) -> float:
    """USD ilə təxmini dəyəri hesablayır."""
    input_cost = (prompt_tokens / 1_000_000) * input_price_per_1m
    output_cost = (completion_tokens / 1_000_000) * output_price_per_1m
    return input_cost + output_cost


def usage_from_response(usage: object | None) -> TokenUsage:
    """OpenAI usage obyektindən TokenUsage qurur."""
    if usage is None:
        return TokenUsage()
    return TokenUsage(
        prompt_tokens=int(getattr(usage, "prompt_tokens", 0) or 0),
        completion_tokens=int(getattr(usage, "completion_tokens", 0) or 0),
        total_tokens=int(getattr(usage, "total_tokens", 0) or 0),
    )


def log_usage(usage: TokenUsage, settings: Settings, label: str = "request") -> None:
    """Token və təxmini dəyəri loqa yazır."""
    cost = estimate_cost(
        usage.prompt_tokens,
        usage.completion_tokens,
        input_price_per_1m=settings.input_price_per_1m,
        output_price_per_1m=settings.output_price_per_1m,
    )
    logger.info(
        "[%s] tokens: prompt=%d completion=%d total=%d | estimated_cost=$%.6f",
        label,
        usage.prompt_tokens,
        usage.completion_tokens,
        usage.total_tokens,
        cost,
    )
    print(
        f"\n--- Token / dəyər ({label}) ---\n"
        f"Prompt: {usage.prompt_tokens} | Completion: {usage.completion_tokens} | "
        f"Total: {usage.total_tokens}\n"
        f"Təxmini dəyər: ${cost:.6f} USD\n"
    )
