"""
Базовые доменные исключения.

Все кастомные исключения наследуются от AppException.
API слой автоматически конвертирует их в HTTP-ответы.
"""

from typing import Any


class AppException(Exception):
    """Базовое исключение приложения."""

    message: str = "Внутренняя ошибка сервера"
    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(
        self,
        message: str | None = None,
        status_code: int | None = None,
        error_code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        if message is not None:
            self.message = message
        if status_code is not None:
            self.status_code = status_code
        if error_code is not None:
            self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundException(AppException):
    """Ресурс не найден."""

    message = "Ресурс не найден"
    status_code = 404
    error_code = "NOT_FOUND"

    def __init__(self, resource: str = "Ресурс", resource_id: Any = None, **kwargs):
        detail_msg = f"{resource} не найден"
        if resource_id is not None:
            detail_msg = f"{resource} с id={resource_id} не найден"
        super().__init__(message=detail_msg, **kwargs)


class AlreadyExistsException(AppException):
    """Ресурс уже существует."""

    message = "Ресурс уже существует"
    status_code = 409
    error_code = "ALREADY_EXISTS"


class ValidationException(AppException):
    """Ошибка валидации бизнес-логики."""

    message = "Ошибка валидации"
    status_code = 422
    error_code = "VALIDATION_ERROR"


class ForbiddenException(AppException):
    """Доступ запрещён."""

    message = "Доступ запрещён"
    status_code = 403
    error_code = "FORBIDDEN"


class UnauthorizedException(AppException):
    """Не авторизован."""

    message = "Не авторизован"
    status_code = 401
    error_code = "UNAUTHORIZED"
