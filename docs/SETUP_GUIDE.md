# Setup Guide

Этот гайд ориентирован на целевую структуру репозитория (см. [../README.md](../README.md) и [ARCHITECTURE.md](ARCHITECTURE.md)). В Step_0 часть runtime-слоёв ещё отсутствует; гайд фиксирует target setup.

## Current vs Target (Step_0, after PROMPT 7)
- **Current:** доступен infra runtime (ORM/repositories/UoW) и integration tests.
- **Target (PROMPT 8+):** Alembic + app/container/main + FastAPI routes/auth + API smoke.

## Prerequisites
- Python 3.12+
- PostgreSQL 16 (optional for dev; primary for prod)
- VS Code / PyCharm

## Development Setup (SQLite)
```bash
python -m venv .venv
source .venv/bin/activate  # on Windows use: .venv\\Scripts\\activate
pip install -e ".[dev]"
cp .env.example .env
python scripts/bootstrap_dev.py
python scripts/seed_demo_data.py
pytest -q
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
На текущем этапе это **target-state команда** (приложение ещё не собрано полностью):
```bash
uvicorn app.main:app --reload
```

## Running Smoke Tests
```bash
python scripts/run_smoke_iteration1.py
```

## Running Current Infra Integration Tests
```bash
python -m pytest -q tests/integration/test_uow_repositories_async.py
ruff check .
ruff format --check .
```

## Troubleshooting
- SQLite locked: убедись, что процессы не держат файл БД открытым; в dev избегай параллельных writer’ов.
- RTL rendering issues: проверь Unicode normalization (не удаляй никуд) и bidi правила. См. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md).

## Hebrew Text Rendering Notes
- Рекомендуемые шрифты: см. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md#font-stack).
- Mixed RTL/LTR: всегда тестировать на документах с числами, латиницей, формулами и кодом.
