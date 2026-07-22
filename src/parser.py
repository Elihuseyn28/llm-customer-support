"""
Checkpoint 5 — Output parsing / validation

LLM həmişə təmiz JSON qaytarmır; əlavə mətn və ya pozulmuş cavabları
təmizləyib Pydantic ilə yoxlayırıq.
"""

from __future__ import annotations

import json
import re
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError


Category = Literal["billing", "technical", "shipping", "account", "other"]
Urgency = Literal["low", "medium", "high"]
Sentiment = Literal["positive", "neutral", "negative"]


class SupportReply(BaseModel):
    """Strukturlaşdırılmış müştəri dəstəyi cavabı."""

    category: Category
    urgency: Urgency
    sentiment: Sentiment
    reply_az: str = Field(min_length=5)
    suggested_actions: list[str] = Field(min_length=1)


class ParseError(Exception):
    """Cavab JSON kimi parse edilə bilmədi."""

    def __init__(self, message: str, raw_text: str) -> None:
        super().__init__(message)
        self.raw_text = raw_text


def _extract_json_blob(text: str) -> str:
    """Markdown və əlavə mətndən JSON hissəsini çıxarır."""
    cleaned = text.strip()

    # ```json ... ``` və ya ``` ... ```
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, re.IGNORECASE)
    if fence:
        return fence.group(1).strip()

    # Birbaşa { ... }
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1]

    return cleaned


def parse_support_reply(raw_text: str) -> SupportReply:
    """Xam LLM mətnini SupportReply-ə çevirir; uğursuz olsa ParseError atır."""
    blob = _extract_json_blob(raw_text)
    try:
        data: Any = json.loads(blob)
    except json.JSONDecodeError as exc:
        raise ParseError(f"JSON decode xətası: {exc}", raw_text) from exc

    try:
        return SupportReply.model_validate(data)
    except ValidationError as exc:
        raise ParseError(f"Sxem validation xətası: {exc}", raw_text) from exc
