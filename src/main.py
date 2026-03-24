"""
FastAPI Application Factory.

Точка входа приложения. Подключает middleware, exception handlers,
DI-контейнер, роутеры, и lifespan.
"""

from contextlib import asynccontextmanager

from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.common.logging import configure_logging, get_logger
from src.api.exception_handlers import register_exception_handlers
from src.api.middlewares import RequestIdMiddleware, LoggingMiddleware
from src.api.v1.router import v1_router
from src.container.providers import (
    DatabaseProvider,
    RepositoryProvider,
    HandlerProvider,
)


logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan — код при старте и остановке приложения.

    Здесь инициализируются ресурсы (БД, кэш и т.д.).
    """
    # ── Startup ──────────────────────────────────────────
    configure_logging(
        log_level=settings.log_level,
        json_logs=settings.log_json,
        log_file=settings.log_file,
    )
    logger.info(
        "app_starting",
        app_name=settings.app_name,
        environment=settings.environment,
        debug=settings.debug,
    )

    yield

    # ── Shutdown ─────────────────────────────────────────
    from src.infrastructure.database.session import engine

    await engine.dispose()
    logger.info("app_stopped")


def create_app() -> FastAPI:
    """Фабрика приложения."""

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
    )

    # ── CORS ─────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Middleware (порядок важен: последний добавленный = первый выполненный)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(RequestIdMiddleware)

    # ── Exception Handlers ───────────────────────────────
    register_exception_handlers(app)

    # ── DI Container (Dishka) ────────────────────────────
    container = make_async_container(
        DatabaseProvider(),
        RepositoryProvider(),
        HandlerProvider(),
    )
    setup_dishka(container, app)

    # ── Routers ──────────────────────────────────────────
    app.include_router(v1_router)

    # ── Health Check ─────────────────────────────────────
    @app.get("/health", tags=["System"])
    async def health_check():
        return {"status": "ok", "service": settings.app_name}

    return app


app = create_app()
