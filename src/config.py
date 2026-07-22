"""Konfiqurasiya — API açarı yalnız mühit dəyişənindən oxunur."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Tətbiq ayarları (.env / mühit dəyişənlərindən)."""

    openai_api_key: str
    openai_model: str
    max_retries: int
    request_timeout: float

    # gpt-4o-mini təxmini qiymətləri (USD / 1M token) — dərs məqsədli
    input_price_per_1m: float = 0.15
    output_price_per_1m: float = 0.60


def load_settings() -> Settings:
    """Mühit dəyişənlərini yoxlayıb Settings qaytarır."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key == "sk-your-api-key-here":
        raise ValueError(
            "OPENAI_API_KEY tapılmadı. .env.example faylını .env kimi kopyalayın "
            "və öz API açarınızı yazın."
        )

    return Settings(
        openai_api_key=api_key,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        max_retries=int(os.getenv("MAX_RETRIES", "3")),
        request_timeout=float(os.getenv("REQUEST_TIMEOUT", "60")),
    )
