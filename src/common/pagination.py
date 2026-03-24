"""
Утилиты пагинации.

Используйте PaginationParams как зависимость в FastAPI endpoints
через Annotated dependency из api/dependencies.py.
"""

from dataclasses import dataclass

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.common.schemas import PaginatedResponse


@dataclass(frozen=True)
class PaginationParams:
    """Параметры пагинации."""

    offset: int = 0
    limit: int = 20


async def paginate(
    session: AsyncSession,
    query: Select,
    params: PaginationParams,
    response_schema: type | None = None,
) -> PaginatedResponse:
    """
    Выполнить запрос с пагинацией и вернуть PaginatedResponse.

    Args:
        session: Async SQLAlchemy сессия.
        query: SELECT-запрос (без offset/limit).
        params: Параметры пагинации.
        response_schema: Pydantic-схема для сериализации (опционально).

    Returns:
        PaginatedResponse с items, total, offset, limit.

    Пример::

        query = select(UserModel).where(UserModel.is_active == True)
        result = await paginate(session, query, PaginationParams(offset=0, limit=10))
    """
    # Подсчёт total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar() or 0

    # Основной запрос с пагинацией
    paginated_query = query.offset(params.offset).limit(params.limit)
    result = await session.execute(paginated_query)
    rows = result.scalars().all()

    # Сериализация (если передана схема)
    if response_schema is not None:
        items = [response_schema.model_validate(row) for row in rows]
    else:
        items = list(rows)

    return PaginatedResponse(
        items=items,
        total=total,
        offset=params.offset,
        limit=params.limit,
    )
