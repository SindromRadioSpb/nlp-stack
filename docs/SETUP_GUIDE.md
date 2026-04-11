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
```bash
python -m venv .venv
source .venv/bin/activate  # on Windows use: .venv\\Scripts\\activate
pip install fastapi uvicorn sqlalchemy aiosqlite asyncpg alembic dependency-injector pydantic-settings httpx asgi-lifespan pytest pytest-asyncio ruff
cp .env.example .env
alembic upgrade head
python -m pytest -q
```

## Production Setup (PostgreSQL)
1. Install PostgreSQL 16.
2. Create DB/user.
3. Configure connection via `.env`:
   - `DATABASE_URL=postgresql+psycopg://...`

## Alembic Setup
```bash
alembic upgrade head
```

## Running the App
```bash
uvicorn app.main:app --reload
```

## Running Current Checks
```bash
python -m pytest -q tests/integration/test_uow_repositories_async.py
python -m pytest -q tests/integration/test_api_smoke.py
ruff check .
ruff format --check .
```

## Troubleshooting
- SQLite locked: убедись, что процессы не держат файл БД открытым; в dev избегай параллельных writer’ов.
- RTL rendering issues: проверь Unicode normalization (не удаляй никуд) и bidi правила. См. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md).

## Hebrew Text Rendering Notes
- Рекомендуемые шрифты: см. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md#font-stack).
- Mixed RTL/LTR: всегда тестировать на документах с числами, латиницей, формулами и кодом.
