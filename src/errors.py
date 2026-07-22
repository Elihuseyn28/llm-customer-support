"""
Checkpoint 4 — Error handling

API xətaları, rate limit, timeout və yenidən cəhd mexanizmi.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from typing import TypeVar

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    OpenAIError,
    RateLimitError,
)

logger = logging.getLogger(__name__)

T = TypeVar("T")

RETRYABLE_EXCEPTIONS = (
    RateLimitError,
    APITimeoutError,
    APIConnectionError,
)


class LLMServiceError(Exception):
    """Ümumi xidmət xətası (istifadəçiyə göstərmək üçün)."""


def is_retryable(exc: BaseException) -> bool:
    """Bu xəta üçün yenidən cəhd mənasızdırsa False qaytarır."""
    if isinstance(exc, RETRYABLE_EXCEPTIONS):
        return True
    if isinstance(exc, APIStatusError):
        # 408, 409, 429, 5xx
        return exc.status_code in {408, 409, 429} or exc.status_code >= 500
    return False


def call_with_retry(
    fn: Callable[[], T],
    *,
    max_retries: int,
    label: str = "openai",
) -> T:
    """
    Uğursuz çağırışları eksponensial gözləmə ilə yenidən cəhd edir.
    ParseError kimi məntiqi xətalar da caller tərəfindən ötürülə bilər.
    """
    last_error: BaseException | None = None

    for attempt in range(1, max_retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 — bilinən OpenAI + parse xətaları
            last_error = exc
            if not is_retryable(exc) and not _is_parse_like(exc):
                logger.error("%s uğursuz (retry yox): %s", label, exc)
                raise LLMServiceError(str(exc)) from exc

            if attempt >= max_retries:
                break

            delay = min(2 ** (attempt - 1), 8)
            # Rate limit varsa Retry-After oxumağa çalışırıq
            if isinstance(exc, RateLimitError):
                delay = max(delay, 3.0)

            logger.warning(
                "%s cəhd %d/%d uğursuz: %s — %.1fs sonra yenidən",
                label,
                attempt,
                max_retries,
                exc,
                delay,
            )
            print(f"[retry] {attempt}/{max_retries}: {exc} → {delay:.1f}s gözlənilir...")
            time.sleep(delay)

    assert last_error is not None
    raise LLMServiceError(
        f"{label}: {max_retries} cəhddən sonra uğursuz — {last_error}"
    ) from last_error


def _is_parse_like(exc: BaseException) -> bool:
    """ParseError import dövrünü qırmaq üçün ada görə yoxlanır."""
    return type(exc).__name__ == "ParseError"


def describe_openai_error(exc: OpenAIError) -> str:
    """İstifadəçi üçün qısa izah."""
    if isinstance(exc, RateLimitError):
        return "Rate limit: çox sorğu göndərilib, bir qədər gözləyin."
    if isinstance(exc, APITimeoutError):
        return "Timeout: API cavab vermədi, yenidən cəhd edin."
    if isinstance(exc, APIConnectionError):
        return "Şəbəkə xətası: internet bağlantısını yoxlayın."
    if isinstance(exc, APIStatusError):
        return f"API status {exc.status_code}: {exc.message}"
    return f"OpenAI xətası: {exc}"
