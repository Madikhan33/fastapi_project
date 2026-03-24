"""
User Queries — DTO для операций чтения.

Примеры — замените под свой проект.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class GetUserQuery:
    """Запрос одного пользователя по ID."""

    user_id: str


@dataclass(frozen=True)
class GetUserByEmailQuery:
    """Запрос пользователя по email."""

    email: str


@dataclass(frozen=True)
class ListUsersQuery:
    """Запрос списка пользователей с пагинацией."""

    offset: int = 0
    limit: int = 20
