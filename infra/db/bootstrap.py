from __future__ import annotations

import asyncio
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy.ext.asyncio import AsyncEngine

from app.config import Settings
from infra.db.session import init_db


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _run_alembic_upgrade_head(settings: Settings) -> None:
    config = Config(str(_project_root() / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", settings.database.async_url)
    command.upgrade(config, "head")


async def bootstrap_database(
    *,
    settings: Settings,
    engine: AsyncEngine,
) -> None:
    mode = settings.app.db_bootstrap_mode
    if mode == "alembic":
        await asyncio.to_thread(_run_alembic_upgrade_head, settings)
        return
    if mode == "metadata":
        await init_db(engine=engine)
