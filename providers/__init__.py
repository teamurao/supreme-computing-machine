"""Фабрика провайдеров LLM.

Использование:

    from providers import get_provider, Message
    provider = get_provider("openrouter")
    result = provider.complete([
        Message("system", "Ты — ассистент."),
        Message("user", "Привет!"),
    ])
    print(result.text)
"""

from __future__ import annotations

from app.config import Settings, get_settings

from .base import CompletionResult, LLMProvider, LLMProviderError, Message
from .openrouter_client import OpenRouterProvider
from .yandex_client import YandexGPTProvider


def get_provider(name: str | None = None, settings: Settings | None = None) -> LLMProvider:
    """Вернуть провайдера по имени.

    Если имя не указано — берём DEFAULT_PROVIDER из .env.
    """
    settings = settings or get_settings()
    provider_name = (name or settings.default_provider).lower()

    if provider_name == "openrouter":
        return OpenRouterProvider(
            api_key=settings.openrouter_api_key,
            model=settings.openrouter_model,
            app_url=settings.openrouter_app_url,
            app_name=settings.openrouter_app_name,
        )
    if provider_name in {"yandex", "yandexgpt"}:
        return YandexGPTProvider(
            api_key=settings.yandex_api_key,
            folder_id=settings.yandex_folder_id,
            model=settings.yandex_model,
            model_version=settings.yandex_model_version,
        )

    raise LLMProviderError(
        f"Неизвестный провайдер: {provider_name!r}. "
        f"Доступные: openrouter, yandex"
    )


__all__ = [
    "CompletionResult",
    "LLMProvider",
    "LLMProviderError",
    "Message",
    "OpenRouterProvider",
    "YandexGPTProvider",
    "get_provider",
]
