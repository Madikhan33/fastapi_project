"""
Database session & engine.

Неизменяемая часть шаблона — просто импортируйте get_db / Base.
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.core.config import settings


engine = create_async_engine(
    settings.get_database_url(),
    echo=settings.db_echo,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    pool_pre_ping=True,
)


async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Базовый класс для всех SQLAlchemy моделей."""

    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency — async сессия БД.

    Пример::

        @router.get("/")
        async def get_items(db: DBSession):
            ...
    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
