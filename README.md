# my-service

Универсальный шаблон для Python-микросервисов на FastAPI.

## Quick Start

```bash
# 1. Клонировать
git clone <repo-url> my-project
cd my-project

# 2. Переименовать
# Замените "my-service" на имя проекта в pyproject.toml и .env

# 3. Окружение
cp .env.example .env
# Отредактируйте .env

# 4. Зависимости
uv sync

# 5. Запуск
uv run uvicorn src.main:app --reload

# 6. Миграции
uv run alembic revision --autogenerate -m "initial"
uv run alembic upgrade head
```

## Структура

```
src/
├── main.py                  # App factory (FastAPI + Dishka)
├── core/                    # Домен (чистый Python)
│   ├── config.py            # Settings (pydantic-settings)
│   ├── exceptions.py        # Базовые исключения → auto HTTP response
│   ├── entities.py          # Доменные сущности (dataclass)
│   ├── repositories.py      # Абстрактные репозитории (ABC)
│   └── value_objects.py     # Value objects
├── common/                  # Общие утилиты
│   ├── logging.py           # structlog + context vars
│   ├── schemas.py           # BaseSchema, PaginatedResponse[T], ErrorResponse
│   └── pagination.py        # paginate() для SQLAlchemy
├── infrastructure/          # Реализации
│   ├── database/
│   │   ├── session.py       # Engine, async_session, Base, get_db()
│   │   ├── models.py        # TimestampMixin, UUIDPrimaryKeyMixin
│   │   └── repositories.py  # SQLAlchemyRepository[T] (generic CRUD)
│   └── cache/               # Redis (заглушка)
├── api/                     # Presentation
│   ├── dependencies.py      # Annotated: DBSession, PaginationDep
│   ├── middlewares.py       # RequestId + Logging middleware
│   ├── exception_handlers.py
│   └── v1/
│       ├── router.py        # Центральный v1 роутер
│       └── users.py         # Пример CRUD
├── application/             # Use-cases
│   └── users/
│       ├── commands.py      # Command DTOs
│       ├── queries.py       # Query DTOs
│       └── handlers.py      # Бизнес-логика
└── container/
    └── providers.py         # Dishka DI providers
```

## Стек

| Компонент | Библиотека |
|---|---|
| API | FastAPI |
| ORM | SQLAlchemy 2.0 (async) |
| Миграции | Alembic |
| Валидация | Pydantic v2 |
| Конфиг | pydantic-settings |
| DI | Dishka |
| Логирование | structlog |
| ASGI | Uvicorn |

## Что неизменяемо (core infrastructure)

Эти файлы **не нужно менять** от проекта к проекту:

- `core/config.py` — Settings
- `infrastructure/database/session.py` — Engine + Base
- `infrastructure/database/repositories.py` — `SQLAlchemyRepository[T]`
- `common/logging.py` — structlog
- `common/schemas.py` — базовые схемы
- `common/pagination.py` — пагинация
- `api/dependencies.py` — `DBSession`, `PaginationDep`
- `api/middlewares.py` — Request ID + Logging
- `api/exception_handlers.py` — обработка ошибок
- `main.py` — app factory

## Что заменяется под проект

- `infrastructure/database/models.py` — ваши модели
- `api/v1/*.py` — ваши эндпоинты
- `application/*/` — ваши use-cases
- `core/entities.py` — ваши доменные сущности
- `container/providers.py` — ваши провайдеры
