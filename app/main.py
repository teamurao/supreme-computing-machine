"""FastAPI-сервис: тонкая обёртка над слоем провайдеров.

Запуск:
    uvicorn app.main:app --reload

Эндпоинты:
    GET  /health           — проверка живости
    GET  /providers        — список доступных провайдеров
    POST /chat             — основной чат-эндпоинт

Пример запроса:
    curl -X POST http://localhost:8000/chat \\
         -H "Content-Type: application/json" \\
         -d '{"message": "Объясни REST API в 3 предложениях"}'
"""

from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from providers import LLMProviderError, Message, get_provider

from .config import get_settings


class ChatRequest(BaseModel):
    message: str = Field(..., description="Сообщение пользователя")
    system_prompt: str | None = Field(
        default=None,
        description="System prompt; если не указан — берётся из .env",
    )
    provider: Literal["openrouter", "yandex"] | None = Field(
        default=None,
        description="Имя провайдера; если не указан — берётся DEFAULT_PROVIDER",
    )
    temperature: float | None = None
    max_tokens: int | None = None


class ChatResponse(BaseModel):
    answer: str
    provider: str
    model: str
    usage: dict | None = None


app = FastAPI(
    title="AI Assistant API",
    description="Бэкенд-сервис для встраивания LLM в продукт",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/providers")
def list_providers() -> dict:
    settings = get_settings()
    return {
        "default": settings.default_provider,
        "available": ["openrouter", "yandex"],
        "models": {
            "openrouter": settings.openrouter_model,
            "yandex": f"{settings.yandex_model}/{settings.yandex_model_version}",
        },
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    settings = get_settings()
    system_prompt = request.system_prompt or settings.default_system_prompt
    temperature = request.temperature if request.temperature is not None else settings.temperature
    max_tokens = request.max_tokens or settings.max_tokens

    try:
        provider = get_provider(request.provider, settings)
        result = provider.complete(
            messages=[
                Message("system", system_prompt),
                Message("user", request.message),
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except LLMProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return ChatResponse(
        answer=result.text,
        provider=result.provider,
        model=result.model,
        usage=result.usage,
    )
