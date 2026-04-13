# Hebrew-first EdTech Platform — русский ↔ иврит

Premium Hebrew-first workstation для русскоязычных студентов и ивритоязычных преподавателей: student learning loop + teacher/content ops loop + review/governance loop на базе document pipeline, Hebrew NLP core и glossary-aware билингвальной медиaции.

## Current Reality
- **Runnable now:** Alembic-owned app shell, FastAPI runtime, health/readiness endpoints, server-rendered student/teacher/reviewer/course-admin/shared-search workspaces.
- **Verified now:** infra integration tests, API behavioural trust layer, SRS queue baseline, cross-role lifecycle visibility, runtime surface hardening, deeper operational side panels, provenance/confidence slice, institutional `course/cohort/admin` APIs and workspaces, deterministic lexical search with retrieval traces, evaluation prep ledger/goldens/metrics smoke, repeatable quality gate, runtime startup smoke, CI-backed gate and deterministic manual QA seed paths.
- **Not complete as product:** deeper course/cohort/admin breadth, richer premium surfaces, full search relevance depth, full evaluation harness, real Hebrew NLP runtime, document pipeline runtime, speech/provider router всё ещё вне mainline perimeter.
- **Immediate focus:** deepen institutional/search/evaluation maturity without activating Hebrew NLP/document/speech runtime in mainline.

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
- `[docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md](docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md)` — implementation-facing module/screen blueprint for pilot and next-stage workspace delivery.
- `[docs/UI_GOVERNANCE_STANDARD_PREMIUM_PLATFORM.md](docs/UI_GOVERNANCE_STANDARD_PREMIUM_PLATFORM.md)` — normative UI governance standard for browser-first desktop/mobile product design, design review, frontend handoff and QA.
- `[docs/PILOT_PRODUCT_REQUIREMENTS.md](docs/PILOT_PRODUCT_REQUIREMENTS.md)` — locked pilot scope, working-pilot definition, in-scope modules/roles and non-goals.
- `[docs/FRONTEND_IMPLEMENTATION_ARCHITECTURE.md](docs/FRONTEND_IMPLEMENTATION_ARCHITECTURE.md)` — SSR-first frontend execution model for pilot UI build over current FastAPI/Jinja2 runtime.
- `[docs/UI_SCREEN_SPECS_PILOT.md](docs/UI_SCREEN_SPECS_PILOT.md)` — buildable pilot screen specs with mandatory blocks, states, permissions and desktop/mobile behavior.
- `[docs/UX_FLOWS_LEARNER.md](docs/UX_FLOWS_LEARNER.md)` / `[docs/UX_FLOWS_TEACHER.md](docs/UX_FLOWS_TEACHER.md)` / `[docs/UX_FLOWS_REVIEWER_ADMIN.md](docs/UX_FLOWS_REVIEWER_ADMIN.md)` — role-task flow contracts for pilot delivery.
- `[docs/UI_COMPONENT_SPEC.md](docs/UI_COMPONENT_SPEC.md)` — reusable component inventory and introduction rules.
- `[docs/UI_STATE_CONTRACTS.md](docs/UI_STATE_CONTRACTS.md)` — canonical loading/error/empty/blocked/retry/autosave/stale contracts.
- `[docs/DESIGN_TOKENS_STANDARD.md](docs/DESIGN_TOKENS_STANDARD.md)` — token baseline for color, typography, spacing, breakpoints and density.
- `[docs/UI_ACCEPTANCE_CRITERIA_PILOT.md](docs/UI_ACCEPTANCE_CRITERIA_PILOT.md)` — shared acceptance basis for design, frontend and QA.
- `[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)` — boundaries, service responsibilities, UX delivery boundary.
- `[docs/GAP_ANALYSIS.md](docs/GAP_ANALYSIS.md)` — current state and gaps.
- `[docs/ROADMAP.md](docs/ROADMAP.md)` — iteration horizon and delivery tracks.
- `[docs/MANUAL_QA_FIXTURES.md](docs/MANUAL_QA_FIXTURES.md)` — deterministic manual QA entities, routes and acceptance path.
- `[docs/EVALUATION_HARNESS.md](docs/EVALUATION_HARNESS.md)` — current mainline evaluation prep slice, suites, manifests, smoke path and status boundaries.
- `[docs/AI_NLP_MODERNIZATION_TRACK.md](docs/AI_NLP_MODERNIZATION_TRACK.md)` — parallel lab/PoC track outside current runtime perimeter.
- `[docs/NLP_PIPELINE_SPEECH_STACK_PREP.md](docs/NLP_PIPELINE_SPEECH_STACK_PREP.md)` — code-level prep registry for future Hebrew NLP, document pipeline, speech, retrieval and integration adapter families.
- `[docs/PREMIUM_UI_UX_LANGUAGE_LEARNING_RECOMMENDATIONS.md](docs/PREMIUM_UI_UX_LANGUAGE_LEARNING_RECOMMENDATIONS.md)` — research-backed premium UI/UX and pedagogy recommendations for Hebrew-first language learning.
- `[docs/INTEGRATION_PLAYBOOK_HEBREW_FIRST.md](docs/INTEGRATION_PLAYBOOK_HEBREW_FIRST.md)` — integration strategy for video, collaboration and institutional delivery surfaces.

Последние два документа являются research-backed planning assets вне текущего runtime perimeter. Они описывают рекомендуемое направление продукта и интеграций, а не уже реализованный product scope.

Blueprint-документ занимает промежуточный слой между research-direction и execution docs: он описывает implementation-facing modules, screens, priorities and dependencies, но не заменяет runtime truth в `README.md`, `docs/ARCHITECTURE.md` и `docs/EPIC_PATCH_REGISTER.md`.
Stack-prep документ занимает такой же промежуточный слой для будущих adapter families: он фиксирует contracts, optional dependency groups и capability flags, но не означает active Hebrew NLP/document/speech runtime.
UI governance standard задаёт обязательные UI rules, anti-patterns и enforcement model для design/frontend/QA, но тоже не является runtime-status документом.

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
    tests/integration/test_course_cohort_api.py `
    tests/integration/test_admin_ops_api.py `
    tests/integration/test_course_admin_workspace.py `
    tests/integration/test_course_assignment_analytics.py `
    tests/integration/test_search_service.py `
    tests/integration/test_search_api.py `
    tests/integration/test_search_workspace_routing.py `
    tests/integration/test_retrieval_trace_visibility.py `
    tests/integration/test_search_nonhappy_paths.py `
    tests/integration/test_evaluation_service.py `
    tests/integration/test_evaluation_api.py `
    tests/integration/test_evaluation_smoke.py `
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
- Seed institutional course/admin fixtures:
  ```powershell
  .\scripts\seed_course_admin_manual_qa.ps1
  ```
- Seed shared search fixtures:
  ```powershell
  .\scripts\seed_search_manual_qa.ps1
  ```
- Open the seeded surfaces documented in [docs/MANUAL_QA_FIXTURES.md](docs/MANUAL_QA_FIXTURES.md).
- Use this path for repeatable manual smoke after reset/reseed, not ad hoc local data.

## Evaluation Prep Baseline
- Run current mainline evaluation smoke:
  ```powershell
  .\scripts\evaluation_smoke.ps1
  ```
- This is an explicit preparation slice for current mainline only. It does **not** mean Hebrew NLP / document / speech runtime evaluation is already active.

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

## Stack Prep Layer
- Prep-only adapter contracts and skeletons now live under `app/contracts/` and `app/adapters/`.
- Optional dependency groups live under `requirements/`.
- Capability flags live in `.env` and `app/config.py`.
- Verify the prep layer with:
  ```powershell
  .\scripts\stack_prep_smoke.ps1
  ```
- This layer exists to support future Hebrew NLP / pipeline / speech implementation without activating those runtime families in current mainline.

## Contributing
См. [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).
