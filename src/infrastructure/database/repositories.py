"""
Реализации репозиториев (адаптеры).

SQLAlchemyRepository — generic CRUD, неизменяемый.
Конкретные репозитории наследуются и добавляют свою логику.
"""

import uuid
from typing import Generic, TypeVar, Type, Sequence

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.session import Base


ModelT = TypeVar("ModelT", bound=Base)


class SQLAlchemyRepository(Generic[ModelT]):
    """
    Generic CRUD-репозиторий для любой SQLAlchemy модели.

    Пример использования::

        class UserRepository(SQLAlchemyRepository[UserModel]):
            model = UserModel

            async def get_by_email(self, email: str) -> UserModel | None:
                query = select(self.model).where(self.model.email == email)
                result = await self.session.execute(query)
                return result.scalar_one_or_none()
    """

    model: Type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> ModelT | None:
        """Получить запись по ID."""
        return await self.session.get(self.model, entity_id)

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[ModelT]:
        """Получить список записей с пагинацией."""
        query = select(self.model).offset(offset).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def create(self, **kwargs) -> ModelT:
        """Создать запись."""
        instance = self.model(**kwargs)
        self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def update(self, entity_id: uuid.UUID, **kwargs) -> ModelT | None:
        """Обновить запись по ID."""
        instance = await self.get_by_id(entity_id)
        if instance is None:
            return None
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def delete(self, entity_id: uuid.UUID) -> bool:
        """Удалить запись по ID. Возвращает True если удалена."""
        instance = await self.get_by_id(entity_id)
        if instance is None:
            return False
        await self.session.delete(instance)
        await self.session.flush()
        return True

    async def count(self) -> int:
        """Подсчитать общее количество записей."""
        query = select(func.count()).select_from(self.model)
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def exists(self, entity_id: uuid.UUID) -> bool:
        """Проверить существование записи по ID."""
        instance = await self.get_by_id(entity_id)
        return instance is not None


# ── Пример: удалите / замените под свой проект ───────────

from src.infrastructure.database.models import UserModel


class UserRepository(SQLAlchemyRepository[UserModel]):
    """Репозиторий пользователей."""

    model = UserModel

    async def get_by_email(self, email: str) -> UserModel | None:
        """Найти пользователя по email."""
        query = select(self.model).where(self.model.email == email)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> UserModel | None:
        """Найти пользователя по username."""
        query = select(self.model).where(self.model.username == username)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
