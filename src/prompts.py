"""
Checkpoint 2 — Prompt Engineering

Strukturlaşdırılmış system/user prompt-lar və few-shot nümunələr.
"""

from __future__ import annotations

SYSTEM_PROMPT = """\
Sən peşəkar müştəri dəstəyi köməkçisisən. Müştəri mesajını oxuyub
yalnız etibarlı JSON obyekti qaytarırsan (markdown və əlavə mətn YOXDUR).

JSON sxemi:
{
  "category": "billing" | "technical" | "shipping" | "account" | "other",
  "urgency": "low" | "medium" | "high",
  "sentiment": "positive" | "neutral" | "negative",
  "reply_az": "müştəriyə Azərbaycan dilində nəzakətli cavab",
  "suggested_actions": ["qısa daxili addım", "..."]
}

Qaydalar:
- Cavab qısa, aydın və nəzakətli olsun.
- Fakt uydurma; bilmədiyin şeyi vəd etmə.
- Yalnız yuxarıdakı JSON-u qaytar.
"""

# Few-shot nümunələr — modelə gözlənilən formatı göstərir
FEW_SHOT_EXAMPLES: list[dict[str, str]] = [
    {
        "role": "user",
        "content": "Sifarişim 2 həftədir gəlməyib, izləmə nömrəsi də işləmir!",
    },
    {
        "role": "assistant",
        "content": (
            '{"category":"shipping","urgency":"high","sentiment":"negative",'
            '"reply_az":"Bağışlayın, gecikmə üçün üzr istəyirik. İzləmə '
            "nömrənizi və sifariş kodunuzu göndərin, dərhal statusunu yoxlayıb "
            'sizə yazacağıq.","suggested_actions":["sifariş statusunu yoxla",'
            '"müştəriyə yeniləmə göndər"]}'
        ),
    },
    {
        "role": "user",
        "content": "Hesabıma daxil ola bilmirəm, şifrəni unutmuşam.",
    },
    {
        "role": "assistant",
        "content": (
            '{"category":"account","urgency":"medium","sentiment":"neutral",'
            '"reply_az":"Şifrə sıfırlama səhifəsindən e-poçtunuza link göndərə '
            "bilərsiniz. Link gəlməsə, spam qovluğunu yoxlayın və ya bizə "
            'qeydiyyat e-poçtunuzu yazın.","suggested_actions":'
            '["şifrə sıfırlama təlimatı göndər","hesab kilidini yoxla"]}'
        ),
    },
]


def build_messages(customer_message: str) -> list[dict[str, str]]:
    """System + few-shot + cari istifadəçi mesajını birləşdirir."""
    messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(FEW_SHOT_EXAMPLES)
    messages.append(
        {
            "role": "user",
            "content": (
                "Aşağıdakı müştəri mesajına uyğun JSON cavab hazırla:\n\n"
                f"{customer_message.strip()}"
            ),
        }
    )
    return messages
