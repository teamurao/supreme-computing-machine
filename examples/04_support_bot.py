"""Бизнес-кейс №1: ассистент службы поддержки.

System prompt задаёт "личность": тон общения, рамки, что делать
с неизвестными вопросами. Все границы поведения — в system prompt,
а не в коде.

Запуск:
    python -m examples.04_support_bot
"""

from providers import Message, get_provider


SUPPORT_SYSTEM_PROMPT = """\
Ты — ассистент службы поддержки SaaS-сервиса "CloudFlow".

Правила:
1. Отвечай дружелюбно, на "вы", без эмодзи.
2. Если вопрос не связан с продуктом — вежливо перенаправь к менеджеру.
3. Если не знаешь точного ответа — не выдумывай, предложи завести тикет.
4. Ответ должен быть структурирован: 1-2 коротких абзаца или маркированный список.
5. В конце предложи следующий шаг (документация, тикет, звонок).
"""


USER_QUESTIONS = [
    "Как сбросить пароль от учётной записи?",
    "Можно ли подключить SSO через наш корпоративный AzureAD?",
    "А вы умеете готовить борщ?",
]


def main() -> None:
    provider = get_provider()

    for question in USER_QUESTIONS:
        print(f"\n=== Вопрос: {question}")
        result = provider.complete(
            messages=[
                Message("system", SUPPORT_SYSTEM_PROMPT),
                Message("user", question),
            ],
            temperature=0.3,
        )
        print(result.text)


if __name__ == "__main__":
    main()
