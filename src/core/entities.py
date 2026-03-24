"""
Доменные сущности.

Чистые Python-объекты без зависимости от SQLAlchemy/Pydantic.
Можно заменить или расширить под конкретный проект.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class BaseEntity:
    """Базовая сущность с id и timestamps."""

    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


# ── Пример: удалите / замените под свой проект ───────────


@dataclass
class UserEntity(BaseEntity):
    """Пример доменной сущности."""

    email: str = ""
    username: str = ""
    is_active: bool = True
