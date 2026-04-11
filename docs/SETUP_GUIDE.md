# Setup Guide

Этот гайд отражает текущий runnable baseline репозитория после PROMPT 8 и фиксирует, что уже работает сейчас, а что остаётся target-state для следующих фаз.

## Current vs Target (Step_0, after PROMPT 8)
- **Current:** доступны Alembic, `app/config.py`, DI container, FastAPI app, health/content/review/assignment/course API smoke и integration tests.
- **Target:** real NLP/document pipeline, richer service layer completeness, production deployment envelope.
- **Immediate focus:** углубление application/service layer без расширения NLP/speech/provider router.

## Prerequisites
- Python 3.12+
- PostgreSQL 16 (optional for dev; primary for prod)
- VS Code / PyCharm

## Development Setup (SQLite)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi uvicorn sqlalchemy aiosqlite asyncpg alembic dependency-injector pydantic-settings httpx asgi-lifespan pytest pytest-asyncio ruff
Copy-Item .env.example .env
python -m alembic upgrade head
python -m pytest -q
```

## Production Setup (PostgreSQL)
1. Install PostgreSQL 16.
2. Create DB/user.
3. Configure connection via `.env`:
   - `DATABASE_URL=postgresql+psycopg://...`

## Alembic Setup
```powershell
python -m alembic upgrade head
```

## Bootstrap Discipline
- `APP_AUTO_INIT_DB=false` — базовый dev/prod режим; schema управляется Alembic.
- `APP_DB_BOOTSTRAP_MODE=alembic` — использовать только вместе с `APP_AUTO_INIT_DB=true`, когда нужен автопрогон миграций на старте.
- `APP_DB_BOOTSTRAP_MODE=metadata` — только для изолированных тестовых окружений.
- После любых ручных изменений схемы truth-source остаётся Alembic history.

## Local Database Reset / Stamp Workflow (PowerShell)
- **Fresh reset (recommended for local SQLite):**
  ```powershell
  if (Test-Path "var\app.sqlite3") { Remove-Item -LiteralPath "var\app.sqlite3" -Force }
  python -m alembic upgrade head
  ```
- **Stamp existing schema without DDL (только если структура уже вручную совпадает с head):**
  ```powershell
  python -m alembic stamp head
  ```
- **Rebuild from scratch after stamp mistakes:**
  ```powershell
  if (Test-Path "var\app.sqlite3") { Remove-Item -LiteralPath "var\app.sqlite3" -Force }
  python -m alembic upgrade head
  ```

## Migration Smoke Checklist (PowerShell)
Минимальный hardening-checklist перед крупными merge:
1. Fresh upgrade на чистой БД.
2. Повторный `upgrade head` (idempotency).
3. Симуляция dirty drift.
4. Deterministic recovery через reset и повторный `upgrade head`.

Готовый автоматизированный прогон:
```powershell
.\scripts\migration_smoke.ps1
```

## Running the App
```powershell
uvicorn app.main:app --reload
```

## Running Current Checks
```powershell
python -m pytest -q tests/integration/test_uow_repositories_async.py
python -m pytest -q tests/integration/test_api_smoke.py
python -m ruff check .
python -m ruff format --check .
```

## Troubleshooting
- SQLite locked: убедись, что процессы не держат файл БД открытым; в dev избегай параллельных writer’ов.
- RTL rendering issues: проверь Unicode normalization (не удаляй никуд) и bidi правила. См. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md).

## Hebrew Text Rendering Notes
- Рекомендуемые шрифты: см. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md#font-stack).
- Mixed RTL/LTR: всегда тестировать на документах с числами, латиницей, формулами и кодом.
