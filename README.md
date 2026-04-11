# Hebrew-first EdTech Platform — русский ↔ иврит

Premium Hebrew-first workstation для русскоязычных студентов и ивритоязычных преподавателей: student learning loop + teacher/content ops loop + review/governance loop на базе document pipeline, Hebrew NLP core и glossary-aware билингвальной медиaции.

## Current Reality (Step_0, after PROMPT 7)
- **Runnable now:** infra/data layer (SQLAlchemy models + async repositories + async UoW) и integration tests.
- **Partially runnable:** standalone infra smoke/tests (`pytest`, import/runtime checks).
- **Not runnable yet as app:** нет `app/main.py`, DI container, FastAPI routes/auth dependencies.
- **Next milestone:** PROMPT 8 (Alembic/bootstrap + app/config/container/main + FastAPI entrypoint + API smoke).

## Quick Start (dev)
1. Install Python 3.12+ (target) and create venv.
2. Install deps:
   ```bash
   pip install -e ".[dev]"
   ```
3. Configure env:
   ```bash
   cp .env.example .env
   ```
4. Bootstrap local DB (SQLite):
   ```bash
   python scripts/bootstrap_dev.py
   python scripts/seed_demo_data.py
   ```
5. Run smoke + tests:
   ```bash
   python scripts/run_smoke_iteration1.py
   pytest -q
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
- Run app (target, not implemented yet in Step_0):
  ```bash
  uvicorn app.main:app --reload
  ```
- Current infra tests:
  ```bash
  python -m pytest -q tests/integration/test_uow_repositories_async.py
  ```
- Full tests:
  ```bash
  pytest -q
  ```
- Lint/format:
  ```bash
  ruff check .
  ruff format .
  ```

## Hebrew-First Notes
RTL/LTR, nikud, морфологическая плотность и омография требуют:
- стабильной bidi-рендеринг модели (split views + safe text normalization),
- confidence/ambiguity UX,
- quality gates (morphology/nikud/OCR reading order/glossary precedence).

См. [docs/HEBREW_FIRST_TECHNICAL_NOTES.md](docs/HEBREW_FIRST_TECHNICAL_NOTES.md).

## Contributing
См. [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).
