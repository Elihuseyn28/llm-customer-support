"""
Əsas biznes məntiqi — bütün checkpoint-ləri birləşdirir.
"""

from __future__ import annotations

import logging
from pathlib import Path

from src.client import chat_completion, chat_completion_stream, create_client
from src.config import Settings, load_settings
from src.cost import TokenUsage, log_usage
from src.errors import LLMServiceError, call_with_retry
from src.parser import ParseError, SupportReply, parse_support_reply
from src.prompts import build_messages

logger = logging.getLogger(__name__)
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"


def setup_logging() -> None:
    LOG_DIR.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(LOG_DIR / "app.log", encoding="utf-8"),
        ],
    )


def generate_support_reply(
    customer_message: str,
    *,
    settings: Settings | None = None,
    stream: bool = False,
) -> tuple[SupportReply, TokenUsage]:
    """
    Müştəri mesajından strukturlaşdırılmış cavab generasiya edir.
    Parse uğursuz olsa (çirkli JSON) yenidən cəhd edir.
    """
    settings = settings or load_settings()
    client = create_client(settings)
    messages = build_messages(customer_message)

    if stream:
        print("\n--- Streaming cavab ---\n")
        chunks: list[str] = []
        for piece in chat_completion_stream(
            client,
            model=settings.openai_model,
            messages=messages,
        ):
            print(piece, end="", flush=True)
            chunks.append(piece)
        print("\n")
        raw = "".join(chunks)
        # Stream-də usage API-dən gəlməyə bilər — sıfır qeyd edirik
        usage = TokenUsage()
        reply = parse_support_reply(raw)
        _append_sample_log(customer_message, raw, reply, usage)
        return reply, usage

    def _attempt() -> tuple[SupportReply, TokenUsage]:
        raw, usage = chat_completion(
            client,
            model=settings.openai_model,
            messages=messages,
        )
        try:
            reply = parse_support_reply(raw)
        except ParseError as exc:
            logger.warning("Parse uğursuz, yenidən cəhd ediləcək: %s", exc)
            raise
        return reply, usage

    try:
        reply, usage = call_with_retry(
            _attempt,
            max_retries=settings.max_retries,
            label="support_reply",
        )
    except LLMServiceError:
        raise
    except ParseError as exc:
        raise LLMServiceError(f"JSON validation uğursuz: {exc}") from exc

    log_usage(usage, settings, label="support_reply")
    _append_sample_log(customer_message, reply.model_dump_json(), reply, usage)
    return reply, usage


def _append_sample_log(
    request: str,
    raw_response: str,
    reply: SupportReply,
    usage: TokenUsage,
) -> None:
    """Nümunə request/response loqu (təqdimat üçün)."""
    LOG_DIR.mkdir(exist_ok=True)
    path = LOG_DIR / "request_response.log"
    with path.open("a", encoding="utf-8") as fh:
        fh.write("=" * 60 + "\n")
        fh.write(f"REQUEST:\n{request}\n\n")
        fh.write(f"RAW_RESPONSE:\n{raw_response}\n\n")
        fh.write(f"PARSED:\n{reply.model_dump_json(indent=2)}\n\n")
        fh.write(
            f"TOKENS: prompt={usage.prompt_tokens} "
            f"completion={usage.completion_tokens} "
            f"total={usage.total_tokens}\n"
        )
        fh.write("=" * 60 + "\n\n")
