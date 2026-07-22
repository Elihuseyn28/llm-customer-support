"""
Checkpoint 1 — API Integration
Checkpoint 3 — Streaming response management

OpenAI klientinin yaradılması, normal və stream sorğuları.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator

from openai import OpenAI

from src.config import Settings
from src.cost import TokenUsage, usage_from_response

logger = logging.getLogger(__name__)


def create_client(settings: Settings) -> OpenAI:
    """API açarı mühitdən gələn Settings ilə klient yaradır."""
    return OpenAI(
        api_key=settings.openai_api_key,
        timeout=settings.request_timeout,
    )


def chat_completion(
    client: OpenAI,
    *,
    model: str,
    messages: list[dict[str, str]],
    temperature: float = 0.2,
) -> tuple[str, TokenUsage]:
    """Adi (non-stream) chat completion — mətn + token usage."""
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content or ""
    usage = usage_from_response(response.usage)
    logger.debug("completion length=%d", len(content))
    return content, usage


def chat_completion_stream(
    client: OpenAI,
    *,
    model: str,
    messages: list[dict[str, str]],
    temperature: float = 0.2,
) -> Iterator[str]:
    """
    Stream rejimində chunk-ları yield edir.
    Qeyd: stream-də usage adətən son frame-də gəlir; bu funksiya yalnız mətni verir.
    """
    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        stream=True,
        # json_object + stream bəzi modellərdə məhdud ola bilər; stream demo üçün açıq saxlayırıq
    )
    for event in stream:
        delta = event.choices[0].delta.content
        if delta:
            yield delta
