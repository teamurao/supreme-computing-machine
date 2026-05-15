"""Фолбэк: если основной провайдер недоступен — переключаемся на резервный.

Паттерн полезен в проде, когда один из провайдеров может упасть
по сети, лимиту или ошибке авторизации.

Запуск:
    python -m examples.03_provider_switch
"""

from providers import LLMProviderError, Message, get_provider


PRIMARY = "openrouter"
FALLBACK = "yandex"


def ask_with_fallback(user_message: str) -> str:
    messages = [
        Message("system", "Ты — лаконичный ассистент. Отвечай в одно предложение."),
        Message("user", user_message),
    ]

    for provider_name in (PRIMARY, FALLBACK):
        try:
            provider = get_provider(provider_name)
            result = provider.complete(messages)
            print(f"[OK через {result.provider} / {result.model}]")
            return result.text
        except LLMProviderError as exc:
            print(f"[FAIL {provider_name}] {exc}")

    raise RuntimeError("Все провайдеры недоступны")


def main() -> None:
    answer = ask_with_fallback("Какой паттерн отказоустойчивости здесь применён?")
    print(answer)


if __name__ == "__main__":
    main()
