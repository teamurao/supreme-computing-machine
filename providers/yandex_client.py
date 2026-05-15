"""YandexGPT — Foundation Models в Yandex Cloud.

API не совместим с OpenAI Chat Completions: используется поле `text`
вместо `content`, modelUri в формате `gpt://<folder_id>/<model>/<version>`,
авторизация — `Api-Key <ключ_сервисного_аккаунта>`.
"""

from __future__ import annotations

import httpx

from .base import CompletionResult, LLMProvider, LLMProviderError, Message


YANDEX_COMPLETION_URL = (
    "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
)


class YandexGPTProvider(LLMProvider):
    name = "yandex"

    def __init__(
        self,
        api_key: str,
        folder_id: str,
        model: str = "yandexgpt-lite",
        model_version: str = "latest",
        timeout: float = 60.0,
    ) -> None:
        if not api_key:
            raise LLMProviderError("YANDEX_API_KEY не задан")
        if not folder_id:
            raise LLMProviderError("YANDEX_FOLDER_ID не задан")

        self._api_key = api_key
        self._folder_id = folder_id
        # modelUri описывает каталог и конкретную модель с версией
        self._model_uri = f"gpt://{folder_id}/{model}/{model_version}"
        self._model_name = f"{model}/{model_version}"
        self._timeout = timeout

    def complete(
        self,
        messages: list[Message],
        *,
        temperature: float = 0.6,
        max_tokens: int = 1500,
    ) -> CompletionResult:
        payload = {
            "modelUri": self._model_uri,
            "completionOptions": {
                "stream": False,
                "temperature": temperature,
                "maxTokens": str(max_tokens),
            },
            # Важно: YandexGPT принимает `text`, а не `content`
            "messages": [{"role": m.role, "text": m.content} for m in messages],
        }
        headers = {
            "Authorization": f"Api-Key {self._api_key}",
            "x-folder-id": self._folder_id,
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.post(
                    YANDEX_COMPLETION_URL, json=payload, headers=headers
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPStatusError as exc:
            raise LLMProviderError(
                f"YandexGPT HTTP {exc.response.status_code}: {exc.response.text}"
            ) from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError(f"YandexGPT network error: {exc}") from exc

        try:
            result = data["result"]
            alternative = result["alternatives"][0]
            text = alternative["message"]["text"]
        except (KeyError, IndexError) as exc:
            raise LLMProviderError(
                f"Неожиданный формат ответа YandexGPT: {data}"
            ) from exc

        return CompletionResult(
            text=text.strip(),
            model=result.get("modelVersion", self._model_name),
            provider=self.name,
            usage=result.get("usage"),
        )
