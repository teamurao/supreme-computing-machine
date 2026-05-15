"""Минимальный пример: один запрос к OpenRouter.

Запуск из корня проекта:
    python -m examples.01_basic_openrouter
"""

from providers import Message, get_provider


def main() -> None:
    provider = get_provider("openrouter")

    result = provider.complete(
        messages=[
            Message("system", "Ты — технический ассистент. Отвечай кратко."),
            Message("user", "Объясни, что такое REST API в 3 предложениях."),
        ],
    )

    print(f"[{result.provider} / {result.model}]")
    print(result.text)


if __name__ == "__main__":
    main()
