"""OpenRouter — единая точка доступа к GPT-5, Claude, Gemini, Llama и др.

Используем официальный openai-sdk: OpenRouter полностью совместим с
протоколом Chat Completions, нужно только подменить base_url и ключ.
"""

from __future__ import annotations

from openai import OpenAI, OpenAIError

from .base import CompletionResult, LLMProvider, LLMProviderError, Message


class OpenRouterProvider(LLMProvider):
    name = "openrouter"

    def __init__(
        self,
        api_key: str,
        model: str = "openai/gpt-4o-mini",
        app_url: str | None = None,
        app_name: str | None = None,
    ) -> None:
        if not api_key:
            raise LLMProviderError("OPENROUTER_API_KEY не задан")

        self._model = model
        # Опциональные заголовки помогают OpenRouter атрибутировать запросы
        # к вашему приложению (отображается в рейтингах и аналитике).
        default_headers = {}
        if app_url:
            default_headers["HTTP-Referer"] = app_url
        if app_name:
            default_headers["X-Title"] = app_name

        self._client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            default_headers=default_headers or None,
        )

    def complete(
        self,
        messages: list[Message],
        *,
        temperature: float = 0.6,
        max_tokens: int = 1500,
    ) -> CompletionResult:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except OpenAIError as exc:
            raise LLMProviderError(f"OpenRouter error: {exc}") from exc

        choice = response.choices[0]
        return CompletionResult(
            text=(choice.message.content or "").strip(),
            model=response.model,
            provider=self.name,
            usage=response.usage.model_dump() if response.usage else None,
        )
