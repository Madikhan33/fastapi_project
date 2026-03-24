"""
User Handlers — бизнес-логика (use cases).

Примеры — замените под свой проект.
Handlers получают зависимости через конструктор (DI).
"""

import uuid

from src.core.exceptions import NotFoundException, AlreadyExistsException
from src.infrastructure.database.repositories import UserRepository
from src.application.users.commands import CreateUserCommand, UpdateUserCommand
from src.application.users.queries import GetUserQuery, GetUserByEmailQuery
from src.infrastructure.database.models import UserModel
from src.common.logging import get_logger


logger = get_logger("user_handler")


class UserCommandHandler:
    """Обработчик команд (записи) для пользователей."""

    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def create(self, command: CreateUserCommand) -> UserModel:
        """Создать нового пользователя."""
        # Проверка уникальности
        if await self.repo.get_by_email(command.email):
            raise AlreadyExistsException(message=f"Email {command.email} уже занят")
        if await self.repo.get_by_username(command.username):
            raise AlreadyExistsException(
                message=f"Username {command.username} уже занят"
            )

        user = await self.repo.create(
            email=command.email,
            username=command.username,
            hashed_password=command.password,  # TODO: hash password
        )
        logger.info("user_created", user_id=str(user.id), email=command.email)
        return user

    async def update(self, command: UpdateUserCommand) -> UserModel:
        """Обновить пользователя."""
        update_data = {
            k: v
            for k, v in {
                "username": command.username,
                "bio": command.bio,
            }.items()
            if v is not None
        }

        user = await self.repo.update(uuid.UUID(command.user_id), **update_data)
        if user is None:
            raise NotFoundException("User", command.user_id)

        logger.info("user_updated", user_id=command.user_id)
        return user


class UserQueryHandler:
    """Обработчик запросов (чтения) для пользователей."""

    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def get_by_id(self, query: GetUserQuery) -> UserModel:
        """Получить пользователя по ID."""
        user = await self.repo.get_by_id(uuid.UUID(query.user_id))
        if user is None:
            raise NotFoundException("User", query.user_id)
        return user

    async def get_by_email(self, query: GetUserByEmailQuery) -> UserModel:
        """Получить пользователя по email."""
        user = await self.repo.get_by_email(query.email)
        if user is None:
            raise NotFoundException("User", query.email)
        return user
