"""
Middleware: Request ID, логирование запросов, CORS.

Подключаются автоматически в main.py — трогать не нужно.
"""

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from src.common.logging import get_logger, set_request_id, set_user_id


logger = get_logger("middleware")


class RequestIdMiddleware(BaseHTTPMiddleware):
    """
    Генерирует уникальный request_id для каждого запроса.

    - Читает из заголовка X-Request-ID (если передан).
    - Если нет — генерирует автоматически.
    - Прокидывает в context vars (доступно через get_request_id()).
    - Добавляет в response header X-Request-ID.
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # Получить или сгенерировать request_id
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())[:8]
        set_request_id(request_id)

        # Сбросить user_id (будет установлен в auth middleware/dependency)
        set_user_id(None)

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Логирует каждый HTTP запрос: метод, path, status, duration.
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        start_time = time.perf_counter()

        response = await call_next(request)

        duration_ms = (time.perf_counter() - start_time) * 1000

        # Не логируем healthcheck чтобы не спамить
        if request.url.path not in ("/health", "/healthz", "/readyz"):
            logger.info(
                "http_request",
                method=request.method,
                path=str(request.url.path),
                status_code=response.status_code,
                duration_ms=round(duration_ms, 2),
                client_ip=request.client.host if request.client else None,
            )

        return response
