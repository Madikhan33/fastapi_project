"""
Application settings.

Все настройки читаются из переменных окружения / .env файла.
Этот модуль — неизменяемая часть шаблона.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent  # project root


class Settings(BaseSettings):
    """Главный конфигурационный класс приложения."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ── App ──────────────────────────────────────────────
    app_name: str = Field(default="my-service", description="Название сервиса")
    app_version: str = Field(default="0.1.0")
    debug: bool = Field(default=False)
    environment: str = Field(default="development")  # development | staging | production

    # ── Server ───────────────────────────────────────────
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    workers: int = Field(default=1)

    # ── Database ─────────────────────────────────────────
    db_host: str = Field(default="localhost")
    db_port: int = Field(default=5432)
    db_user: str = Field(default="postgres")
    db_password: str = Field(default="postgres")
    db_name: str = Field(default="app_db")
    db_echo: bool = Field(default=False)
    db_pool_size: int = Field(default=20)
    db_max_overflow: int = Field(default=0)

    # ── Redis ────────────────────────────────────────────
    redis_host: str = Field(default="localhost")
    redis_port: int = Field(default=6379)
    redis_db: int = Field(default=0)
    redis_password: str | None = Field(default=None)

    # ── Auth / Security ──────────────────────────────────
    secret_key: str = Field(default="change-me-in-production")
    access_token_expire_minutes: int = Field(default=30)
    refresh_token_expire_days: int = Field(default=7)

    # ── Logging ──────────────────────────────────────────
    log_level: str = Field(default="INFO")
    log_json: bool = Field(default=False)  # True в production
    log_file: str | None = Field(default=None)

    # ── CORS ─────────────────────────────────────────────
    cors_origins: list[str] = Field(default=["*"])

    # ── Computed ─────────────────────────────────────────
    def get_database_url(self, async_driver: bool = True) -> str:
        """Формирует DSN для подключения к PostgreSQL."""
        driver = "postgresql+asyncpg" if async_driver else "postgresql+psycopg2"
        return (
            f"{driver}://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    def get_redis_url(self) -> str:
        """Формирует DSN для подключения к Redis."""
        password_part = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{password_part}{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Singleton для настроек. Кэшируется при первом вызове."""
    return Settings()


settings = get_settings()
