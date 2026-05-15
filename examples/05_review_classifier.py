"""Бизнес-кейс №2: классификатор отзывов с JSON-выходом.

Демонстрирует приём: жёсткий формат ответа задаётся в system prompt
+ low temperature → детерминированный результат, который безопасно
парсить кодом и записывать в БД/CRM.

Запуск:
    python -m examples.05_review_classifier
"""

import json

from providers import Message, get_provider


CLASSIFIER_SYSTEM_PROMPT = """\
Ты — классификатор клиентских отзывов.

Задача: для каждого отзыва вернуть строго JSON следующего формата:
{
  "sentiment": "positive" | "neutral" | "negative",
  "topic": "delivery" | "product_quality" | "support" | "price" | "other",
  "urgency": "low" | "medium" | "high",
  "summary": "одно предложение"
}

Правила:
- Возвращай ТОЛЬКО JSON, без markdown-обёрток и пояснений.
- Если отзыв содержит угрозу негатива в соцсетях — urgency = "high".
- Если упомянуты деньги или возврат — topic = "price".
"""


REVIEWS = [
    "Курьер опоздал на 3 часа, заказ остыл. Если не вернёте деньги — напишу везде!",
    "Нормально, ничего особенного. Доставка вовремя.",
    "Сапёрно отзывчивая поддержка, помогли разобраться за 5 минут. Спасибо!",
]


def classify(provider, review: str) -> dict:
    result = provider.complete(
        messages=[
            Message("system", CLASSIFIER_SYSTEM_PROMPT),
            Message("user", review),
        ],
        temperature=0.1,
        max_tokens=300,
    )
    try:
        return json.loads(result.text)
    except json.JSONDecodeError:
        return {"error": "model returned invalid JSON", "raw": result.text}


def main() -> None:
    provider = get_provider()

    for review in REVIEWS:
        print(f"\nОтзыв: {review}")
        print(json.dumps(classify(provider, review), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
