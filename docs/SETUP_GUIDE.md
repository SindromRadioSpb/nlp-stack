# Setup Guide

Этот гайд отражает текущий runnable baseline репозитория и фиксирует repeatable local verification path: migrations, quality gate, deterministic manual QA fixtures и current-mainline evaluation smoke.

## Current vs Target
- **Current:** доступны Alembic-owned FastAPI shell, student/teacher/reviewer/course-admin/search workspaces, regression suite, quality gate, runtime startup smoke, evaluation smoke, CI-backed gate и multiple manual QA seed paths.
- **Target:** deeper premium surfaces, fuller service completeness, real Hebrew NLP/document pipeline runtime, production deployment envelope.
- **Immediate focus:** deepen institutional breadth, retrieval/search maturity and evaluation/evidence discipline while keeping current trustworthy shell stable.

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
.\scripts\quality_gate.ps1
```

## Optional Prep Dependency Groups
Future runtime families are split into optional prep groups:
```powershell
pip install -r requirements\nlp.txt
pip install -r requirements\pipeline.txt
pip install -r requirements\speech.txt
pip install -r requirements\retrieval.txt
pip install -r requirements\integrations.txt
```

These groups are prep-only. Installing them does not activate Hebrew NLP, document pipeline or speech runtime in the current app.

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
.\scripts\quality_gate.ps1
```

## Stack Prep Smoke
```powershell
.\scripts\stack_prep_smoke.ps1
```

This verifies:
- adapter contracts import;
- prep-only adapter skeletons import;
- capability flags resolve correctly;
- no future family is accidentally runtime-active.

## CI-backed Merge Gate
- Canonical workflow:
  `.github/workflows/quality-gate.yml`
- Rule:
  app-impacting patches should not be treated as `verified` without a green local PowerShell gate and a green CI-backed gate on push/PR.

## Deterministic Manual QA Fixtures
```powershell
.\scripts\seed_workspace_manual_qa.ps1
.\scripts\seed_course_admin_manual_qa.ps1
.\scripts\seed_search_manual_qa.ps1
.\scripts\evaluation_smoke.ps1
```

Seeded routes and role contexts are documented in:
- [MANUAL_QA_FIXTURES.md](MANUAL_QA_FIXTURES.md)

The seed path is reset-first for SQLite dev baseline and intended for repeatable manual acceptance, smoke/demo verification and trust-sensitive shell checks.

## Troubleshooting
- SQLite locked: убедись, что процессы не держат файл БД открытым; в dev избегай параллельных writer’ов.
- RTL rendering issues: проверь Unicode normalization (не удаляй никуд) и bidi правила. См. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md).

## Hebrew Text Rendering Notes
- Рекомендуемые шрифты: см. [HEBREW_FIRST_TECHNICAL_NOTES.md](HEBREW_FIRST_TECHNICAL_NOTES.md#font-stack).
- Mixed RTL/LTR: всегда тестировать на документах с числами, латиницей, формулами и кодом.
