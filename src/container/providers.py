"""
Dishka DI Providers.

Центральная конфигурация зависимостей.
Dishka автоматически разрешает зависимости по типам.
"""

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.infrastructure.database.session import async_session
from src.infrastructure.database.repositories import UserRepository
from src.application.users.handlers import UserCommandHandler, UserQueryHandler


class DatabaseProvider(Provider):
    """Провайдер для DB-сессий."""

    scope = Scope.REQUEST

    @provide
    async def get_session(self) -> AsyncSession:
        async with async_session() as session:
            yield session


class RepositoryProvider(Provider):
    """Провайдер для репозиториев."""

    scope = Scope.REQUEST

    @provide
    def get_user_repository(self, session: AsyncSession) -> UserRepository:
        return UserRepository(session)

    # Добавляйте новые репозитории здесь:
    # @provide
    # def get_order_repository(self, session: AsyncSession) -> OrderRepository:
    #     return OrderRepository(session)


class HandlerProvider(Provider):
    """Провайдер для use-case handlers."""

    scope = Scope.REQUEST

    @provide
    def get_user_command_handler(self, repo: UserRepository) -> UserCommandHandler:
        return UserCommandHandler(repo)

    @provide
    def get_user_query_handler(self, repo: UserRepository) -> UserQueryHandler:
        return UserQueryHandler(repo)
