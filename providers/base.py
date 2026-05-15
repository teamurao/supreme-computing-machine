"""Абстракция провайдера LLM.

Слой провайдера изолирует бизнес-логику от конкретного API.
Когда понадобится сменить OpenRouter на YandexGPT (или наоборот),
бизнес-код менять не нужно — достаточно подменить реализацию.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Message:
    """Единый формат сообщения для всех провайдеров.

    role: "system" | "user" | "assistant"
    content: текст сообщения.
    """

    role: str
    content: str


@dataclass
class CompletionResult:
    """Унифицированный ответ от LLM."""

    text: str
    model: str
    provider: str
    usage: dict | None = None


class LLMProvider(ABC):
    """Контракт, которому должны соответствовать все провайдеры."""

    name: str = "base"

    @abstractmethod
    def complete(
        self,
        messages: list[Message],
        *,
        temperature: float = 0.6,
        max_tokens: int = 1500,
    ) -> CompletionResult:
        """Сгенерировать ответ на список сообщений (включая system prompt)."""


class LLMProviderError(RuntimeError):
    """Любая ошибка обращения к провайдеру (сеть, авторизация, лимиты)."""
