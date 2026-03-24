"""
Структурированный логгинг на базе structlog.

Модуль полностью готов к использованию — просто вызовите configure_logging()
при старте приложения, затем используйте get_logger() в любом модуле.
"""

import sys
import logging
import uuid
import time
from typing import Any
from contextvars import ContextVar
from datetime import datetime, timezone
from functools import wraps

import structlog
from structlog.types import Processor


# ── Context Variables ────────────────────────────────────

request_id_ctx: ContextVar[str | None] = ContextVar("request_id", default=None)
user_id_ctx: ContextVar[str | None] = ContextVar("user_id", default=None)


def get_request_id() -> str | None:
    """Получить текущий request_id из контекста."""
    return request_id_ctx.get()


def set_request_id(request_id: str | None = None) -> str:
    """Установить request_id в контекст. Генерирует новый если не передан."""
    rid = request_id or str(uuid.uuid4())[:8]
    request_id_ctx.set(rid)
    return rid


def get_user_id() -> str | None:
    """Получить текущий user_id из контекста."""
    return user_id_ctx.get()


def set_user_id(user_id: str | None) -> None:
    """Установить user_id в контекст."""
    user_id_ctx.set(user_id)


# ── structlog Processors ────────────────────────────────


def add_request_context(
    logger: logging.Logger,
    method_name: str,
    event_dict: dict[str, Any],
) -> dict[str, Any]:
    """Добавляет request_id и user_id из контекста в каждый лог."""
    request_id = get_request_id()
    user_id = get_user_id()

    if request_id:
        event_dict["request_id"] = request_id
    if user_id:
        event_dict["user_id"] = user_id

    return event_dict


def add_timestamp(
    logger: logging.Logger,
    method_name: str,
    event_dict: dict[str, Any],
) -> dict[str, Any]:
    """Добавляет ISO timestamp."""
    event_dict["timestamp"] = datetime.now(timezone.utc).isoformat()
    return event_dict


def sanitize_sensitive_data(
    logger: logging.Logger,
    method_name: str,
    event_dict: dict[str, Any],
) -> dict[str, Any]:
    """Маскирует sensitive данные (пароли, токены и т.д.)."""
    sensitive_keys = {
        "password",
        "token",
        "access_token",
        "refresh_token",
        "secret",
        "api_key",
        "authorization",
        "cookie",
    }

    for key in list(event_dict.keys()):
        key_lower = key.lower()
        if any(s in key_lower for s in sensitive_keys):
            event_dict[key] = "***REDACTED***"

    return event_dict


# ── Configure ────────────────────────────────────────────


def configure_logging(
    log_level: str = "INFO",
    json_logs: bool = False,
    log_file: str | None = None,
) -> None:
    """
    Настраивает structlog + stdlib logging.

    Вызывайте один раз при старте приложения (в lifespan / main.py).
    """
    if json_logs:
        renderer: Processor = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(
            colors=True,
            exception_formatter=structlog.dev.plain_traceback,
        )

    shared_processors: list[Processor] = [
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        add_timestamp,
        add_request_context,
        sanitize_sensitive_data,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]

    structlog.configure(
        processors=shared_processors
        + [
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
        foreign_pre_chain=shared_processors,
    )

    # — Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    handlers: list[logging.Handler] = [console_handler]

    # — File handler (опционально)
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        handlers.append(file_handler)

    # — Root logger
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    for handler in handlers:
        root_logger.addHandler(handler)
    root_logger.setLevel(getattr(logging, log_level.upper()))

    # — Подавление шума от библиотек
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


# ── Public API ───────────────────────────────────────────


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Получить структурированный логгер."""
    return structlog.get_logger(name)


# ── Decorator ────────────────────────────────────────────


def log_execution(
    logger: structlog.stdlib.BoundLogger | None = None,
    log_args: bool = False,
    log_result: bool = False,
):
    """
    Декоратор для логирования входа/выхода из функции.

    Поддерживает и sync, и async функции.

    Пример::

        @log_execution(log_args=True)
        async def create_user(email: str, name: str) -> User:
            ...
    """

    def decorator(func):
        _logger = logger or get_logger(func.__module__)
        func_name = func.__qualname__

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.perf_counter()

            log_data: dict[str, Any] = {"function": func_name}
            if log_args and kwargs:
                log_data["args_keys"] = list(kwargs.keys())

            _logger.debug("function_start", **log_data)

            try:
                result = await func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start_time) * 1000

                result_log: dict[str, Any] = {
                    "function": func_name,
                    "duration_ms": round(duration_ms, 2),
                }
                if log_result and result is not None:
                    result_log["result_type"] = type(result).__name__

                _logger.debug("function_complete", **result_log)
                return result

            except Exception as e:
                duration_ms = (time.perf_counter() - start_time) * 1000
                _logger.error(
                    "function_error",
                    function=func_name,
                    duration_ms=round(duration_ms, 2),
                    error_type=type(e).__name__,
                    error_message=str(e),
                    exc_info=True,
                )
                raise

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.perf_counter()

            log_data: dict[str, Any] = {"function": func_name}
            if log_args and kwargs:
                log_data["args_keys"] = list(kwargs.keys())

            _logger.debug("function_start", **log_data)

            try:
                result = func(*args, **kwargs)
                duration_ms = (time.perf_counter() - start_time) * 1000

                result_log: dict[str, Any] = {
                    "function": func_name,
                    "duration_ms": round(duration_ms, 2),
                }
                if log_result and result is not None:
                    result_log["result_type"] = type(result).__name__

                _logger.debug("function_complete", **result_log)
                return result

            except Exception as e:
                duration_ms = (time.perf_counter() - start_time) * 1000
                _logger.error(
                    "function_error",
                    function=func_name,
                    duration_ms=round(duration_ms, 2),
                    error_type=type(e).__name__,
                    error_message=str(e),
                    exc_info=True,
                )
                raise

        import asyncio

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator
