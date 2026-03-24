"""
Базовые Pydantic-схемы.

Используются во всём проекте как основа для request/response моделей.
"""

import uuid
from datetime import datetime
from typing import Generic, TypeVar, Sequence

from pydantic import BaseModel, ConfigDict, Field


T = TypeVar("T")


# ── Base ─────────────────────────────────────────────────


class BaseSchema(BaseModel):
    """Базовая схема с общими настройками."""

    model_config = ConfigDict(
        from_attributes=True,   # orm_mode=True (v2)
        populate_by_name=True,  # alias + field name 
        use_enum_values=True,
        arbitrary_types_allowed=True,
    )


# ── Timestamps ───────────────────────────────────────────


class TimestampSchema(BaseSchema):
    """Схема с timestamps — наследуйте для ответов с датами."""

    created_at: datetime
    updated_at: datetime


# ── Paginated Response ───────────────────────────────────


class PaginatedResponse(BaseSchema, Generic[T]):
    """
    Универсальный ответ с пагинацией.

    Пример::

        PaginatedResponse[UserResponse](
            items=[...],
            total=100,
            offset=0,
            limit=20,
        )
    """

    items: Sequence[T]
    total: int
    offset: int
    limit: int

    @property
    def has_next(self) -> bool:
        return (self.offset + self.limit) < self.total

    @property
    def has_prev(self) -> bool:
        return self.offset > 0

    @property
    def pages(self) -> int:
        if self.limit == 0:
            return 0
        return (self.total + self.limit - 1) // self.limit


# ── Error Response ───────────────────────────────────────


class ErrorResponse(BaseSchema):
    """Стандартный формат ошибки API."""

    error_code: str = Field(description="Код ошибки")
    message: str = Field(description="Сообщение для разработчика")
    details: dict | None = Field(default=None, description="Дополнительные данные")


# ── Common ID-based schemas ──────────────────────────────


class IDResponse(BaseSchema):
    """Ответ, содержащий только ID созданного ресурса."""

    id: uuid.UUID


class StatusResponse(BaseSchema):
    """Ответ с простым status-сообщением."""

    status: str = "ok"
    message: str | None = None
