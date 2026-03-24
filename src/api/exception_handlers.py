"""
Глобальные обработчики исключений.

Автоматически конвертируют AppException → JSON response.
Подключаются в main.py.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from src.core.exceptions import AppException
from src.common.logging import get_logger


logger = get_logger("exception_handler")


def register_exception_handlers(app: FastAPI) -> None:
    """Регистрирует все обработчики исключений на приложение."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        """Обработка доменных исключений → JSON с правильным status code."""
        logger.warning(
            "app_exception",
            error_code=exc.error_code,
            message=exc.message,
            status_code=exc.status_code,
            path=str(request.url.path),
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error_code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Обработка ошибок валидации Pydantic → 422 с деталями."""
        logger.warning(
            "validation_error",
            path=str(request.url.path),
            errors=str(exc.errors()),
        )
        return JSONResponse(
            status_code=422,
            content={
                "error_code": "VALIDATION_ERROR",
                "message": "Ошибка валидации входных данных",
                "details": exc.errors(),
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """Обработка необработанных исключений → 500."""
        logger.error(
            "unhandled_exception",
            path=str(request.url.path),
            error_type=type(exc).__name__,
            error_message=str(exc),
            exc_info=True,
        )
        return JSONResponse(
            status_code=500,
            content={
                "error_code": "INTERNAL_ERROR",
                "message": "Внутренняя ошибка сервера",
                "details": None,
            },
        )
