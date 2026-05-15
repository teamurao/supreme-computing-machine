"""Минимальный пример: один запрос к YandexGPT.

Тот же бизнес-код, что и для OpenRouter — меняется только имя провайдера.
В этом и смысл слоя абстракции.

Запуск:
    python -m examples.02_basic_yandex
"""

from providers import Message, get_provider


def main() -> None:
    provider = get_provider("yandex")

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
