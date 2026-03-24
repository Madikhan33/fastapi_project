"""
Абстрактные репозитории (порты).

Определяют интерфейс, не знают об SQLAlchemy.
Реализации — в infrastructure/database/repositories.py.
"""

import uuid
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Sequence


T = TypeVar("T")


class AbstractRepository(ABC, Generic[T]):
    """Generic CRUD интерфейс для любой сущности."""

    @abstractmethod
    async def get_by_id(self, entity_id: uuid.UUID) -> T | None:
        """Получить сущность по ID."""
        ...

    @abstractmethod
    async def get_all(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[T]:
        """Получить список сущностей с пагинацией."""
        ...

    @abstractmethod
    async def create(self, entity: T) -> T:
        """Создать сущность."""
        ...

    @abstractmethod
    async def update(self, entity: T) -> T:
        """Обновить сущность."""
        ...

    @abstractmethod
    async def delete(self, entity_id: uuid.UUID) -> None:
        """Удалить сущность по ID."""
        ...

    @abstractmethod
    async def count(self) -> int:
        """Подсчитать общее количество записей."""
        ...


# ── Пример: удалите / замените под свой проект ───────────


class AbstractUserRepository(AbstractRepository[T]):
    """Интерфейс репозитория пользователей. Расширяет базовый CRUD."""

    @abstractmethod
    async def get_by_email(self, email: str) -> T | None:
        """Найти пользователя по email."""
        ...

    @abstractmethod
    async def get_by_username(self, username: str) -> T | None:
        """Найти пользователя по username."""
        ...
