#!/usr/bin/env python3
"""
LLM Customer Support — CLI giriş nöqtəsi.

İstifadə:
  python main.py "Sifarişim gecikir"
  python main.py --stream "Hesabıma daxil ola bilmirəm"
  python main.py   # interaktiv rejim
"""

from __future__ import annotations

import argparse
import json
import sys

from src.app import generate_support_reply, setup_logging
from src.config import load_settings
from src.errors import LLMServiceError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Müştəri dəstəyi cavab generatoru (OpenAI LLM)",
    )
    parser.add_argument(
        "message",
        nargs="?",
        help="Müştəri mesajı (boş buraxılsa interaktiv soruşulur)",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Cavabı stream rejimində göstər",
    )
    args = parser.parse_args(argv)

    setup_logging()

    try:
        settings = load_settings()
    except ValueError as exc:
        print(f"Konfiqurasiya xətası: {exc}", file=sys.stderr)
        return 1

    message = args.message or input("Müştəri mesajını yazın: ").strip()
    if not message:
        print("Mesaj boş ola bilməz.", file=sys.stderr)
        return 1

    print(f"Model: {settings.openai_model}")
    print(f"Mesaj: {message}\n")

    try:
        reply, usage = generate_support_reply(
            message,
            settings=settings,
            stream=args.stream,
        )
    except LLMServiceError as exc:
        print(f"Xəta: {exc}", file=sys.stderr)
        return 2

    print("--- Strukturlaşdırılmış cavab ---")
    print(json.dumps(reply.model_dump(), ensure_ascii=False, indent=2))
    if usage.total_tokens:
        print(
            f"\nTokenlər: {usage.total_tokens} "
            f"(prompt={usage.prompt_tokens}, completion={usage.completion_tokens})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
