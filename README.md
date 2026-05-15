# AI Agents Workshop: OpenRouter + YandexGPT

Учебный проект для занятия "Как встроить AI-агента в свой продукт".
Длительность: 90 минут.

## Что внутри

- `lesson-plan.md` — поминутный план занятия.
- `checklist.md` — чек-лист готовности преподавателя и студента.
- `scenarios.md` — практические сценарии для разбора в классе.
- `providers/` — слой провайдеров LLM (абстракция + OpenRouter + YandexGPT).
- `app/` — FastAPI-сервис с эндпоинтом `/chat`.
- `examples/` — CLI-скрипты для живой демонстрации каждого этапа.
- `prompts/` — каталог System Prompt и бизнес-кейсов.

## Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                   ваш продукт / бэкенд                       │
│                                                              │
│   FastAPI /chat ──┐         CLI / cron / queue worker        │
│                   │              │                           │
│                   ▼              ▼                           │
│             ┌────────────────────────┐                       │
│             │   get_provider(name)   │  ← фабрика            │
│             └────────────┬───────────┘                       │
│                          ▼                                   │
│              ┌──────────────────────┐                        │
│              │  LLMProvider (abc)   │  ← единый контракт     │
│              └──────┬──────┬────────┘                        │
│                     │      │                                 │
│         ┌───────────▼┐    ┌▼───────────────┐                 │
│         │ OpenRouter │    │  YandexGPT     │                 │
│         │ (gpt, claude,│  │ (yandexgpt)    │                 │
│         │  gemini ... )│  │                │                 │
│         └────────────┘    └────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

Слой `LLMProvider` изолирует бизнес-логику от конкретного API.
Поменять провайдера — изменить одну переменную окружения.

## Быстрый старт

### 1. Установка

```bash
python -m venv .venv
.\.venv\Scripts\activate    # Windows
# source .venv/bin/activate  # macOS / Linux
pip install -r requirements.txt
```

### 2. Заполнить `.env`

```bash
cp .env.example .env
# или на Windows: copy .env.example .env
```

Откройте `.env` и подставьте свои ключи:

- **OpenRouter:** [openrouter.ai/keys](https://openrouter.ai/keys) → создать ключ.
- **YandexGPT:**
  1. В консоли Yandex Cloud создать сервисный аккаунт.
  2. Выдать роль `ai.languageModels.user`.
  3. Создать API-ключ для сервисного аккаунта.
  4. Скопировать `folder_id` из URL консоли.

### 3. Запустить CLI-пример

```bash
python -m examples.01_basic_openrouter
python -m examples.02_basic_yandex
python -m examples.03_provider_switch
python -m examples.04_support_bot
python -m examples.05_review_classifier
python -m examples.06_product_description
```

### 4. Запустить FastAPI

```bash
uvicorn app.main:app --reload
```

Открыть http://localhost:8000/docs (Swagger UI).

Пример запроса:

```bash
curl -X POST http://localhost:8000/chat ^
     -H "Content-Type: application/json" ^
     -d "{\"message\": \"Объясни REST API в 3 предложениях\", \"provider\": \"openrouter\"}"
```

## Управление ключами: правила гигиены

1. `.env` — **никогда** не коммитим (см. `.gitignore`).
2. В коде — только `os.getenv(...)` или `pydantic-settings`.
3. В продакшене — секрет-менеджер (Yandex Lockbox / Vault / AWS SM),
   а не `.env` на сервере.
4. Один ключ — один сервис. При утечке отзываем точечно.
5. Ставьте на стороне провайдера **лимит расхода** на ключ (на OpenRouter
   это делается в настройках ключа).

## Структура файлов

```
ai-agents/
├── README.md
├── lesson-plan.md
├── checklist.md
├── scenarios.md
├── requirements.txt
├── .env.example
├── .gitignore
├── app/
│   ├── __init__.py
│   ├── config.py          # pydantic-settings, чтение .env
│   └── main.py            # FastAPI: /health, /providers, /chat
├── providers/
│   ├── __init__.py        # фабрика get_provider(name)
│   ├── base.py            # LLMProvider (abc), Message, CompletionResult
│   ├── openrouter_client.py
│   └── yandex_client.py
├── examples/
│   ├── 01_basic_openrouter.py
│   ├── 02_basic_yandex.py
│   ├── 03_provider_switch.py
│   ├── 04_support_bot.py
│   ├── 05_review_classifier.py
│   └── 06_product_description.py
└── prompts/
    ├── system_prompts.md  # 10 шаблонов System Prompt
    └── business_cases.md  # подбор провайдера/модели под задачу
```

## Компетенции на выходе

- Подключать внешние API (OpenRouter, YandexGPT) к бизнес-логике.
- Проектировать слой абстракции над LLM-провайдерами.
- Управлять ключами и секретами через `.env` и секрет-менеджеры.
- Настраивать "личность" ассистента через System Prompt под задачу.
- Выбирать провайдера/модель/температуру под бизнес-кейс.
