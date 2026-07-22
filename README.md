# LLM Customer Support

Junior səviyyəli LLM tapşırığı: OpenAI API ilə müştəri dəstəyi cavab generatoru.

Layihə bütün qiymətləndirmə kriteriyalarını əhatə edir:

| Checkpoint | Bal | Fayl(lar) |
|---|---|---|
| 1. API Integration | 15 | `src/config.py`, `src/client.py` |
| 2. Prompt Engineering | 25 | `src/prompts.py` |
| 3. Streaming | 15 | `src/client.py` (`chat_completion_stream`) |
| 4. Error Handling | 15 | `src/errors.py` |
| 5. Output Parsing / Validation | 20 | `src/parser.py` |
| 6. Cost / Token Awareness | 10 | `src/cost.py` |

## Tələblər

- Python 3.10+
- OpenAI API açarı ([platform.openai.com](https://platform.openai.com/api-keys))

## Quraşdırma

```bash
cd llm-customer-support
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## API açarının konfiqurasiyası

1. `.env.example` faylını `.env` kimi kopyalayın.
2. Öz açarınızı yazın — **əsl açarı heç vaxt GitHub-a push etməyin**.

```bash
# Windows
copy .env.example .env

# macOS / Linux
# cp .env.example .env
```

`.env` nümunəsi:

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
MAX_RETRIES=3
REQUEST_TIMEOUT=60
```

## İşə salma

```bash
# Bir mesajla
python main.py "Sifarişim 2 həftədir gəlməyib"

# Stream rejimi
python main.py --stream "Hesabıma daxil ola bilmirəm"

# İnteraktiv
python main.py
```

## Nümunə cavab

```json
{
  "category": "shipping",
  "urgency": "high",
  "sentiment": "negative",
  "reply_az": "Bağışlayın, gecikmə üçün üzr istəyirik...",
  "suggested_actions": ["sifariş statusunu yoxla", "müştəriyə yeniləmə göndər"]
}
```

## Loqlar

- `logs/sample_request_response.log` — təqdimat üçün nümunə request/response
- `logs/request_response.log` — proqram işləyəndə avtomatik yazılır
- `logs/app.log` — ümumi tətbiq loqu

## Keyfiyyət yoxlamaları (Quality Checks)

- API açarı kodda hardcoded deyil — yalnız `.env` / mühit dəyişəni
- JSON gözləniləndə model əlavə mətn qaytarsa: extract + Pydantic validation + retry
- Rate limit / timeout / şəbəkə xətaları üçün eksponensial backoff

## Layihə strukturu

```
llm-customer-support/
├── main.py
├── requirements.txt
├── .env.example
├── README.md
├── logs/
│   └── sample_request_response.log
└── src/
    ├── config.py
    ├── client.py
    ├── prompts.py
    ├── errors.py
    ├── parser.py
    ├── cost.py
    └── app.py
```
