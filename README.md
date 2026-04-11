# Hebrew-first EdTech Platform — русский ↔ иврит

Premium Hebrew-first workstation для русскоязычных студентов и ивритоязычных преподавателей: student learning loop + teacher/content ops loop + review/governance loop на базе document pipeline, Hebrew NLP core и glossary-aware билингвальной медиaции.

## Current Reality (Step_0 baseline)
- **Runnable now:** Alembic baseline, `app/config.py`, DI container, FastAPI app factory, `app/main.py`, health/content/review/assignment/course API smoke.
- **Verified now:** infra integration tests + API behavioural trust layer + runtime import + query/index tuning groundwork + first production Student Reading Workspace slice + PATCH-032 SRS queue baseline + Teacher Authoring Workspace shell + Reviewer/Governance Workspace shell + cross-role lifecycle visibility across all three shells.
- **Not complete as product:** real NLP/document pipeline/speech/provider router всё ещё вне текущей фазы.
- **Immediate focus after this step:** surface hardening и richer premium shells, затем deeper provenance/confidence panels.

## Quick Start (dev)
1. Install Python 3.12+ (target) and create venv.
2. Install deps:
   ```powershell
   pip install fastapi uvicorn sqlalchemy aiosqlite asyncpg alembic dependency-injector pydantic-settings httpx asgi-lifespan pytest pytest-asyncio ruff
   ```
3. Configure env:
   ```powershell
   Copy-Item .env.example .env
   ```
4. Bootstrap local DB (SQLite):
   ```powershell
   python -m alembic upgrade head
   ```
5. Run app:
   ```powershell
   uvicorn app.main:app --reload
   ```
6. Run smoke + tests:
   ```powershell
   python -m pytest -q tests/integration/test_uow_repositories_async.py
   python -m pytest -q tests/integration/test_api_smoke.py
   ```

По умолчанию `APP_AUTO_INIT_DB=false`, и dev schema принадлежит Alembic. Режим `APP_DB_BOOTSTRAP_MODE=metadata` разрешён только для изолированных тестовых сценариев.
При конфликте локальной схемы и миграций используйте reset:
```powershell
if (Test-Path "var\app.sqlite3") { Remove-Item -LiteralPath "var\app.sqlite3" -Force }
python -m alembic upgrade head
```
Для полного migration hardening-check запускайте:
```powershell
.\scripts\migration_smoke.ps1
```

## Architecture Diagram (high level)
```text
┌──────────┐  ┌────────────┐  ┌──────────────┐
│ Frontend │→ │   FastAPI  │→ │    Services   │
│ (future) │  │   Router   │  │  (Business)   │
└──────────┘  └────────────┘  └──────────────┘
                                     │
                       ┌──────────┐  │  ┌──────────────┐
                       │  ORM +   │←┘  │    NLP/AI     │
                       │   Repo   │    │   Adapters    │
                       └────┬─────┘    └──────────────┘
                            │
                       ┌────┴─────┐
                       │ Postgres │
                       │  /SQLite │
                       └──────────┘
```

## Technology Stack
| Component | Tech |
|---|---|
| Language | Python 3.12+ |
| ORM | SQLAlchemy 2.0+ (async + sync) |
| Validation | Pydantic v2 |
| API | FastAPI (async) |
| DB | PostgreSQL (primary), SQLite (dev fallback) |
| Migrations | Alembic |
| DI | dependency-injector |
| Config | pydantic-settings + `.env` |
| Testing | pytest, pytest-asyncio |
| Vector Store | Qdrant |
| Hebrew NLP | DictaLM, HebPipe/YAP, Nakdan (adapters) |

## Execution Documents
- `[docs/EPIC_PATCH_REGISTER.md](docs/EPIC_PATCH_REGISTER.md)` — active epics, patches, dependencies, evidence.
- `[docs/UI_UX_EXECUTION_PLAN.md](docs/UI_UX_EXECUTION_PLAN.md)` — workspace delivery, navigation model, Hebrew-first interaction rules, UX acceptance framing.
- `[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)` — boundaries, service responsibilities, UX delivery boundary.
- `[docs/GAP_ANALYSIS.md](docs/GAP_ANALYSIS.md)` — current state and gaps.
- `[docs/ROADMAP.md](docs/ROADMAP.md)` — iteration horizon and delivery tracks.

## Key Features (P0)
- Role-based workspaces: Student, Teacher, Reviewer, Admin (без “одного экрана на всех”).
- Bilingual reading workspace: RTL-safe Hebrew pane + RU explanation/glossary panels.
- ContentPackage-centric model: импорт → разбор → обогащение → адаптация → review → publish → reuse.
- Mandatory review gates + versioning + audit trail.
- Hebrew-first quality surfaces: morphology/lemma/nikud/ambiguity как first-class артефакты.

## Project Structure (target)
```text
app/                # domain, DTO, contracts, services, use-cases
infra/db/            # migrations, models, repositories, unit_of_work
api/v1/              # FastAPI routes
ai/                  # Hebrew NLP, bilingual mediation, provider router, speech
document_pipeline/   # ingest/OCR/parse/layout/segmentation
scripts/             # bootstrap, seed, smoke, eval
tests/               # unit/integration/regression
docs/                # architecture, roadmap, setup, ADR
```

## Development
- Run app:
  ```powershell
  uvicorn app.main:app --reload
  ```
- Current infra tests:
  ```powershell
  python -m pytest -q tests/integration/test_uow_repositories_async.py
  ```
- Current API smoke:
  ```powershell
  python -m pytest -q tests/integration/test_api_smoke.py
  ```
- Event-driven analytics baseline:
  `GET /api/v1/analytics/packages/{package_id}/learning`
- Full tests:
  ```powershell
  python -m pytest -q
  ```
- Lint/format:
  ```powershell
  python -m ruff check .
  python -m ruff format .
  ```

## Hebrew-First Notes
RTL/LTR, nikud, морфологическая плотность и омография требуют:
- стабильной bidi-рендеринг модели (split views + safe text normalization),
- confidence/ambiguity UX,
- quality gates (morphology/nikud/OCR reading order/glossary precedence).

См. [docs/HEBREW_FIRST_TECHNICAL_NOTES.md](docs/HEBREW_FIRST_TECHNICAL_NOTES.md).

## Contributing
См. [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).
