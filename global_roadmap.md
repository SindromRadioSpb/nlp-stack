# Global Roadmap — Hebrew-first EdTech Platform

**Baseline (as-is):** starter pack v0.2.0 даёт SQL migrations (raw), domain entities/policies, DTO/contracts, частично services + ORM models + repositories + concrete `SQLAlchemyUnitOfWork`, scripts bootstrap/seed/smoke и каркас тестов, но **полностью отсутствуют**: Application Layer (config/DI/use-cases), API Layer (FastAPI routes/auth), NLP/AI adapters (hebrew NLP core, document pipeline, bilingual mediation, provider router).

## Iteration 1 — P0 Foundation Slice
### Goal
Доказать end-to-end core loop: Teacher может создать package из документа, прикрепить units, провести glossary+review gate, опубликовать assignment; Student может получить reading workspace payload с RTL-safe представлением и базовыми артефактами (без “реального NLP”).

### In Scope
- Application Layer: конфигурация, DI container, app factory.
- API Layer (FastAPI): минимальный набор endpoints под “smoke flow” Iteration 1.
- Auth: минимальный bearer/dev auth + role-mode guard на уровне роутов.
- DB runtime: session factory, UoW wiring (SQLite dev, Postgres optional).
- Quality gates (минимум): review gate (publish only if approved), glossary precedence resolution, audit events.
- Hebrew-first UI payload rules: корректные поля для RTL/LTR split view (в payload, не фронтенд).

### Out of Scope
- Реальные OCR/document pipeline и real Hebrew NLP (только интерфейсы и fake adapters).
- STT/TTS, speaking/writing engines.
- Qdrant/vectorstore, production retrieval.
- Полноценный admin UI/панели (только API и smoke verification).

### Files
Create:
- `app/config.py`
- `app/container.py`
- `app/main.py`
- `api/v1/auth.py`
- `api/v1/content_packages.py`
- `api/v1/glossary.py`
- `api/v1/review.py`
- `api/v1/assignments.py`
- `api/v1/search.py`
- `api/v1/health.py`
- `.env.example`
- `docs/SETUP_GUIDE.md` (actionable dev run)

Modify:
- `infra/db/session.py` (unified SQLite/Postgres session factory)
- `infra/db/unit_of_work.py` (привести Protocol в соответствие concrete wiring)
- `app/services/*.py` (минимальная корректность контрактов/ошибок, убрать явные stubs в course/learning/analytics или пометить как P1)
- `tests/integration/*` (добавить API-level smoke tests без внешней сети)
- `scripts/run_smoke_iteration1.py` (использовать app container + API client как опцию)

### Dependencies
- База: raw migrations/ORM models/repositories/UoW должны быть импортированы из starter pack v0.2.0.

### Definition of Done
- Teacher flow: `POST /v1/content-packages/from-document` → `POST /v1/content-packages/{id}/text-units` → `POST /v1/glossary/{package_id}/candidates` → `POST /v1/review/bundles` → `POST /v1/review/bundles/{id}/decision` → `POST /v1/assignments/publish` завершается без ошибок на SQLite.
- Review gate: publish endpoint возвращает 409/400 если bundle не approved.
- Hebrew-first: reading payload содержит `source_text_he/adapted_text_he` и пометки для RTL-safe rendering; смешанный RTL/LTR текст не ломает сериализацию/валидацию DTO.
- Тесты: `pytest` проходит локально (unit+integration) без сети.

### Effort & Risks
- Effort: **L** (нужен слой приложения + auth + API + wiring).
- Risks:
  - Риск: “scope creep” в реальный NLP/document pipeline. Mitigation: fake adapters только за интерфейсами + жёсткий DoD на API smoke.
  - Риск: рассинхрон Protocol UoW vs concrete. Mitigation: выровнять interface и добавить mypy/ruff gate.

## Iteration 2 — P0 Hardening + P1 Pedagogical
### Goal
Сделать Iteration 1 “credible premium core”: повторяемость learning loop (SRS), версия/дифф, audit trail и минимальная наблюдаемость.

### In Scope
- Learning State/SRS: реальные write/read пути (`learning_event`, `srs_card`), минимальная рекомендация next action.
- Versioning: `artifact_version` как snapshot и дифф/rollback (на уровне API и сервиса).
- Observability: provider invocation log (пока без внешних провайдеров), audit events полно.
- Index/search hardening: traceability и базовые search scopes.

### Out of Scope
- Полный curriculum designer и assessment builder.
- Реальный OCR и morphology quality gate как модель.

### Files
Create:
- `app/services/learning_state_service.py` (заменить stub на реальный сервис)
- `infra/db/repositories/learning_repository.py` (write-path: events, SRS queue)
- `api/v1/learning.py`
- `docs/HEBREW_FIRST_TECHNICAL_NOTES.md` (конкретные RTL/nikud/morphology правила)

Modify:
- `infra/db/models/learning_models.py` (если требуется для constraints/indexes)
- `app/domain/policies.py` (укрепить инварианты: snapshot immutability, publish gating)
- `tests/regression/*` (превратить регресс-гейты в реально исполняемые на fixtures)

### Dependencies
- Iteration 1 API/app layer должна быть стабильной.

### Definition of Done
- SRS: `POST /v1/learning/events` и `GET /v1/learning/srs-queue` работают, очередь не пустая после событий.
- Versioning: publish assignment создаёт/проверяет `artifact_version`, есть endpoint compare versions.
- Audit: ключевые действия пишут `audit_event`.
- Hebrew-first: никуд/безникудные формы сохраняются и отображаются в DTO без потерь нормализации.

### Effort & Risks
- Effort: **L/XL** (learning model + versioning + тесты + миграционные корректировки).
- Risks:
  - Риск: сложность SRS и персонализации. Mitigation: минимальный SRS stage model, затем расширение.
  - Риск: дифф форматов payload. Mitigation: стабильный JSON schema + regression tests.

## Iteration 3 — Institutionalization
### Goal
Сделать продукт пригодным для регулярных teaching operations: курс/когорты, задания, контентная библиотека, reviewer workflows на потоке.

### In Scope
- Course/Cohort operations: CRUD + роли + cohort analytics минимум.
- Content Library: list/search/filter по packages/documents/glossaries.
- Assessment builder MVP (без сложной автоматизации).
- Admin console API: roles, scopes, retention policies (API-уровень).

### Out of Scope
- Enterprise deployments, speech.

### Files
Create:
- `api/v1/courses.py`
- `api/v1/cohorts.py`
- `api/v1/admin.py`
- `app/services/course_service.py` (заменить stub)
- `infra/db/repositories/course_repository.py` (заменить stub)
- `docs/ARCHITECTURE.md` (current vs target, data flows)

Modify:
- `infra/db/models/course_models.py` (constraints/indexes под списки/фильтры)
- `app/dto/*` (пагинация/фильтры/refs)
- `tests/integration/*` (cohort/course flows)

### Dependencies
- Iteration 2 learning/versioning/audit должны быть устойчивы.

### Definition of Done
- Teacher может вести когорту: создать курс/модуль/урок, назначить assignment, увидеть список submissions.
- Reviewer queue масштабируется на “десятки” items без ручного SQL.
- Admin может управлять roles/scopes через API.

### Effort & Risks
- Effort: **XL**.
- Risks:
  - Риск: рост сложности permission model. Mitigation: строгая матрица ролей + тесты на guards.
  - Риск: DB performance (inbox/list views). Mitigation: индексы + pagination + explain plans.

## Iteration 4 — Hebrew Premium Expansion
### Goal
Добавить differentiators: Hebrew-specific quality gates (morphology/nikud/omography), glossary-first workflows и advanced reading study mode.

### In Scope
- Hebrew NLP adapters (минимум 1 локальный провайдер + eval harness): tokenization/morphology/nikud suggestions + confidence.
- Glossary improvements: precedence UI payload, term locks, provenance.
- Document ingest MVP для Hebrew PDF/text (без полного OCR): segmentation/layout baseline.

### Out of Scope
- STT speaking practice, enterprise.

### Files
Create:
- `ai/hebrew_nlp_core/adapter.py`
- `ai/hebrew_nlp_core/normalization.py`
- `ai/hebrew_nlp_core/morphology.py`
- `ai/hebrew_nlp_core/diacritics.py`
- `ai/hebrew_nlp_core/ambiguity.py`
- `document_pipeline/ingest/service.py`
- `document_pipeline/parse/service.py`
- `api/v1/nlp.py`
- `api/v1/document_pipeline.py`
- `docs/EVALUATION_GATES.md`

Modify:
- `tests/regression/test_morphology_regression.py` (реальные golden sets)
- `tests/regression/test_ocr_reading_order_regression.py` (минимальный ingest/parse gate)

### Dependencies
- Iteration 1–3 должны обеспечить стабильное publish/review/versioning.

### Definition of Done
- NLP endpoint выдаёт `HebrewAnalysisResultDTO` по `TextUnitDTO` с confidence и ambiguity flags.
- Review workflow умеет блокировать publish по NLP confidence ниже порога (policy).
- Документный ingest отдаёт стабильный reading order для RTL (в простых случаях).

### Effort & Risks
- Effort: **XL**.
- Risks:
  - Риск: качество/скорость Hebrew NLP. Mitigation: eval gates + быстрый fallback на review/manual.
  - Риск: RTL layout ошибки в документах. Mitigation: gate на reading order + ручная коррекция.

## Iteration 5 — Speech / Advanced / Enterprise
### Goal
Контролируемо расшириться: speech (TTS/STT), provider routing/quotas, enterprise local mode, advanced observability.

### In Scope
- Speech adapters (TTS для чтения + STT как optional).
- Provider router runtime + logging (`provider_invocation_log`).
- Deployment hardening: docker/CI, env policies, retention.
- Advanced observability dashboards (минимум: structured logs + traces ids).

### Out of Scope
- “Agentic orchestration” без guardrails (только behind feature flags).

### Files
Create:
- `ai/speech/tts.py`
- `ai/speech/stt.py`
- `ai/provider_router/default_router.py`
- `api/v1/speech.py`
- `api/v1/providers.py`
- `docker-compose.dev.yml`
- `.github/workflows/test.yml`
- `docs/ROADMAP.md` (обновить timeline + risk register)

Modify:
- `infra/db/models/telemetry_models.py` (provider logs/traces)
- `tests/regression/test_retrieval_faithfulness_regression.py` (faithfulness + citations)

### Dependencies
- Iteration 4: NLP adapters и evaluation gates.

### Definition of Done
- TTS: Student reading flow может озвучить Hebrew текст и сохранить trace.
- Provider router: все внешние вызовы проходят через policy router, пишут логи invocations.
- CI: тесты и lint запускаются на PR.

### Effort & Risks
- Effort: **XL**.
- Risks:
  - Риск: privacy/PII (speech/логирование). Mitigation: retention policy + redaction + env gating.
  - Риск: нестабильность зависимости моделей. Mitigation: pinned versions + offline cache + smoke.

## Roadmap Matrix
| Iteration | Key Deliverables | Files | Scope | Effort | Depends on |
|---|---|---|---|---|---|
| 1 | App layer + FastAPI endpoints под core loop | `app/*`, `api/v1/*`, `.env.example` | P0 foundations | L | starter pack v0.2.0 baseline |
| 2 | SRS/learning + versioning + audit hardening | `api/v1/learning.py`, learning repos/services | P0 hardening + P1 depth | L/XL | Iteration 1 |
| 3 | Courses/cohorts/admin + library ops | `api/v1/courses.py`, `api/v1/admin.py` | Institutionalization | XL | Iteration 2 |
| 4 | Hebrew NLP + doc ingest + eval gates | `ai/*`, `document_pipeline/*` | Premium differentiators | XL | Iteration 3 |
| 5 | Speech + provider router + CI/Docker | `ai/speech/*`, workflows/compose | Controlled expansion | XL | Iteration 4 |

