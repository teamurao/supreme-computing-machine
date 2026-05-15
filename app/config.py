"""Конфигурация приложения через переменные окружения.

Все ключи и параметры читаются из .env с помощью pydantic-settings.
Никогда не храните секреты в коде — только в .env (локально) или
в секрет-хранилище (Yandex Lockbox, Vault, AWS Secrets Manager и т.п.).
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    default_provider: str = "openrouter"

    openrouter_api_key: str = ""
    openrouter_model: str = "openai/gpt-4o-mini"
    openrouter_app_url: str | None = None
    openrouter_app_name: str | None = None

    yandex_api_key: str = ""
    yandex_folder_id: str = ""
    yandex_model: str = "yandexgpt-lite"
    yandex_model_version: str = "latest"

    temperature: float = 0.6
    max_tokens: int = 1500

    default_system_prompt: str = (
        "Ты — полезный ассистент. Отвечай кратко и по делу, на русском языке."
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Кэшируем настройки: .env читается один раз за процесс."""
    return Settings()
