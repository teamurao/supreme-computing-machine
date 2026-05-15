"""Бизнес-кейс №3: генератор SEO-описаний товаров.

System prompt задаёт стиль и SEO-требования, user-сообщение —
структурированные данные карточки. Так LLM встраивается в пайплайн
наполнения каталога: характеристики -> готовое описание -> в БД.

Запуск:
    python -m examples.06_product_description
"""

import json

from providers import Message, get_provider


COPYWRITER_SYSTEM_PROMPT = """\
Ты — копирайтер интернет-магазина электроники.

Из JSON с характеристиками сгенерируй:
- title: до 70 символов, с ключевым словом в начале.
- description: 2-3 абзаца, ~300-500 символов, дружелюбный тон.
- bullets: 4-6 пунктов в стиле "выгода для клиента".

Верни строго JSON без markdown:
{"title": "...", "description": "...", "bullets": ["...", "..."]}
"""


PRODUCT = {
    "category": "Беспроводные наушники",
    "brand": "SoundWave",
    "model": "Aero Pro",
    "features": [
        "активное шумоподавление до 35 дБ",
        "автономность 8 часов + 24 с кейсом",
        "Bluetooth 5.3",
        "защита IPX5",
    ],
    "price_rub": 7990,
}


def main() -> None:
    provider = get_provider()

    result = provider.complete(
        messages=[
            Message("system", COPYWRITER_SYSTEM_PROMPT),
            Message("user", json.dumps(PRODUCT, ensure_ascii=False)),
        ],
        temperature=0.7,
        max_tokens=600,
    )

    print(f"[{result.provider} / {result.model}]\n")
    try:
        print(json.dumps(json.loads(result.text), ensure_ascii=False, indent=2))
    except json.JSONDecodeError:
        print(result.text)


if __name__ == "__main__":
    main()
