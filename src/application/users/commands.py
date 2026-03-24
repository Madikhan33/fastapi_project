"""
User Commands — DTO для операций записи.

Примеры — замените под свой проект.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CreateUserCommand:
    """Команда создания пользователя."""

    email: str
    username: str
    password: str


@dataclass(frozen=True)
class UpdateUserCommand:
    """Команда обновления пользователя."""

    user_id: str
    username: str | None = None
    bio: str | None = None


@dataclass(frozen=True)
class DeleteUserCommand:
    """Команда удаления пользователя."""

    user_id: str
