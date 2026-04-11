# Hebrew-first EdTech Platform — русский ↔ иврит

Premium Hebrew-first workstation для русскоязычных студентов и ивритоязычных преподавателей: student learning loop + teacher/content ops loop + review/governance loop на базе document pipeline, Hebrew NLP core и glossary-aware билингвальной медиaции.

## Current Reality
- **Runnable now:** Alembic-owned app shell, FastAPI runtime, health/readiness endpoints, server-rendered student/teacher/reviewer workspaces.
- **Verified now:** infra integration tests, API behavioural trust layer, SRS queue baseline, cross-role lifecycle visibility, runtime surface hardening, deeper operational side panels, deeper continuity/trust slice, repeatable quality gate, runtime startup smoke, CI-backed gate and deterministic manual QA seed path.
- **Not complete as product:** course/admin breadth, deeper premium surfaces, real Hebrew NLP runtime, document pipeline runtime, speech/provider router всё ещё вне mainline perimeter.
- **Immediate focus:** move into institutional breadth deliberately: `course/cohort/admin`, `search/retrieval`, then explicit evaluation/evidence preparation before Hebrew NLP/document/speech runtime.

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
   .\scripts\quality_gate.ps1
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
Для deterministic manual QA fixtures:
```powershell
.\scripts\seed_workspace_manual_qa.ps1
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
- `[docs/MANUAL_QA_FIXTURES.md](docs/MANUAL_QA_FIXTURES.md)` — deterministic manual QA entities, routes and acceptance path.
- `[docs/AI_NLP_MODERNIZATION_TRACK.md](docs/AI_NLP_MODERNIZATION_TRACK.md)` — parallel lab/PoC track outside current runtime perimeter.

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
- Current API and workspace regression:
  ```powershell
  python -m pytest -q `
    tests/integration/test_api_smoke.py `
    tests/integration/test_workspace_nonhappy_paths.py `
    tests/integration/test_workspace_operational_panels.py `
    tests/integration/test_workspace_provenance_confidence.py `
    tests/integration/test_governance_regression.py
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
  python -m ruff format --check .
  ```
- Canonical merge ritual:
  ```powershell
  .\scripts\quality_gate.ps1
  ```
- CI-backed merge gate:
  `.github/workflows/quality-gate.yml`

## Manual QA Baseline
- Seed deterministic student/teacher/reviewer fixtures:
  ```powershell
  .\scripts\seed_workspace_manual_qa.ps1
  ```
- Open the seeded surfaces documented in [docs/MANUAL_QA_FIXTURES.md](docs/MANUAL_QA_FIXTURES.md).
- Use this path for repeatable manual smoke after reset/reseed, not ad hoc local data.

## Hebrew-First Notes
RTL/LTR, nikud, морфологическая плотность и омография требуют:
- стабильной bidi-рендеринг модели (split views + safe text normalization),
- confidence/ambiguity UX,
- quality gates (morphology/nikud/OCR reading order/glossary precedence).

См. [docs/HEBREW_FIRST_TECHNICAL_NOTES.md](docs/HEBREW_FIRST_TECHNICAL_NOTES.md).

## Parallel Hebrew-first Modernization Track (lab / PoC)
Следующие направления документированы, но не активированы в текущем runtime perimeter:
- evaluation/trace groundwork;
- embeddings + reranker;
- Docling conversion prep;
- Surya/Tesseract fallback;
- HebPipe/YAP;
- faster-whisper + ivrit.ai;
- DictaLM 3.0 via vLLM/TGI.

Они описаны как controlled parallel track в [docs/AI_NLP_MODERNIZATION_TRACK.md](docs/AI_NLP_MODERNIZATION_TRACK.md). Правило остаётся прежним: trustworthy shell first, premium AI runtime later.

## Contributing
См. [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).
