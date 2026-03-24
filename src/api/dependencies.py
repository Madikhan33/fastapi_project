"""
Annotated Dependencies — лучшие практики FastAPI.

Используйте эти типы-зависимости вместо Depends() напрямую в сигнатурах.
Это делает код чище и DRY.

Пример::

    @router.get("/users")
    async def list_users(
        db: DBSession,
        pagination: PaginationDep,
    ) -> PaginatedResponse[UserResponse]:
        ...
"""

from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.session import get_db
from src.common.pagination import PaginationParams


# ── Database session ─────────────────────────────────────

DBSession = Annotated[AsyncSession, Depends(get_db)]
"""Аннотированная зависимость для получения async DB сессии."""


# ── Pagination ───────────────────────────────────────────


def get_pagination(
    offset: int = Query(default=0, ge=0, description="Сдвиг от начала списка"),
    limit: int = Query(default=20, ge=1, le=100, description="Кол-во записей на страницу"),
) -> PaginationParams:
    """FastAPI dependency для параметров пагинации."""
    return PaginationParams(offset=offset, limit=limit)


PaginationDep = Annotated[PaginationParams, Depends(get_pagination)]
"""Аннотированная зависимость для пагинации."""
