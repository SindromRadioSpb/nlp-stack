from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    driver: str = Field(default="sqlite", alias="DB_DRIVER")
    sqlite_path: str = Field(default="var/app.sqlite3", alias="DB_SQLITE_PATH")
    host: str = Field(default="localhost", alias="DB_HOST")
    port: int = Field(default=5432, alias="DB_PORT")
    name: str = Field(default="hebrew_edtech", alias="DB_NAME")
    user: str = Field(default="app", alias="DB_USER")
    password: str = Field(default="password", alias="DB_PASSWORD")
    pool_size: int = Field(default=5, alias="DB_POOL_SIZE")
    max_overflow: int = Field(default=10, alias="DB_MAX_OVERFLOW")

    @property
    def is_sqlite(self) -> bool:
        return self.driver == "sqlite"

    @property
    def async_url(self) -> str:
        if self.is_sqlite:
            db_path = Path(self.sqlite_path)
            db_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite+aiosqlite:///{db_path.as_posix()}"
        return (
            f"postgresql+asyncpg://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
        )

    @property
    def sync_url(self) -> str:
        if self.is_sqlite:
            db_path = Path(self.sqlite_path)
            db_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{db_path.as_posix()}"
        return (
            f"postgresql://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
        )


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    name: str = Field(default="Hebrew EdTech Platform", alias="APP_NAME")
    version: str = Field(default="0.1.0", alias="APP_VERSION")
    debug: bool = Field(default=False, alias="APP_DEBUG")
    secret_key: str = Field(default="change-me-in-production", alias="APP_SECRET_KEY")
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000"],
        alias="APP_CORS_ORIGINS",
    )
    api_prefix: str = Field(default="/api/v1", alias="APP_API_PREFIX")
    auto_init_db: bool = Field(default=False, alias="APP_AUTO_INIT_DB")
    db_bootstrap_mode: Literal["alembic", "metadata"] = Field(
        default="alembic",
        alias="APP_DB_BOOTSTRAP_MODE",
    )


class Settings:
    def __init__(self) -> None:
        self.database = DatabaseSettings()
        self.app = AppSettings()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def reload_settings() -> Settings:
    get_settings.cache_clear()
    return get_settings()
