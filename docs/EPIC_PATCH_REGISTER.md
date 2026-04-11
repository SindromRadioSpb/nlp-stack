# Epic & Patch Register — Hebrew-first EdTech Platform

## Purpose
`docs/EPIC_PATCH_REGISTER.md` фиксирует исполнение: какие эпики реально активны, какими patch-сериями они закрываются, что блокирует следующий шаг, и какое evidence требуется для перевода работы в `verified`.

Документ отличается от других источников так:
- `docs/ROADMAP.md` задаёт итерации и стратегический горизонт.
- `docs/GAP_ANALYSIS.md` фиксирует текущее состояние и пробелы.
- `docs/ARCHITECTURE.md` и ADR задают архитектурные границы и законы.
- `docs/EPIC_PATCH_REGISTER.md` управляет исполнением: active epics, operational patches, зависимости, evidence и document sync.

Ежедневное использование:
- перед новым крупным изменением определить `Epic ID`;
- открыть или обновить relevant patches;
- явно зафиксировать expected evidence;
- обновить зависимые source-of-truth docs, если меняется baseline;
- использовать этот файл как рабочую плоскость управления исполнением, а не как обзорный narrative.

## Canonical Usage Rules
- `docs/ROADMAP.md` отвечает за стратегические итерации и delivery horizon.
- `docs/GAP_ANALYSIS.md` отвечает за текущее состояние, gaps и priority matrix.
- `docs/ARCHITECTURE.md` и ADR отвечают за boundaries, anti-responsibilities и архитектурные законы.
- `docs/UI_UX_EXECUTION_PLAN.md` отвечает за UI/UX delivery logic: workspace map, navigation model, interaction rules, acceptance framing.
- `docs/EPIC_PATCH_REGISTER.md` отвечает за исполнение: active epics, patch series, status transitions, dependencies и evidence.
- Обновление этого документа обязательно при открытии/закрытии epic, запуске patch-серии, переводе patch в `implemented`, переводе patch в `verified` и любом изменении execution baseline.
- Если patch меняет baseline проекта, вместе с этим документом должны быть синхронизированы `README.md`, `docs/GAP_ANALYSIS.md`, `docs/ARCHITECTURE.md` и при необходимости `docs/ROADMAP.md`.

## Status Vocabulary

### Epic Status
| Status | Meaning |
|---|---|
| `planned` | Эпик признан нужным, но execution ещё не стартовал. |
| `active` | Эпик находится в текущем execution horizon. |
| `blocked` | Эпик упёрся в dependency, architectural rule или runtime risk. |
| `done` | Обязательный объём работ реализован, но verification рамка ещё не закрыта полностью. |
| `verified` | Эпик подтверждён кодом, тестами, runtime evidence и синхронизированной документацией. |

### Patch Status
| Status | Meaning |
|---|---|
| `planned` | Patch определён, но работа ещё не началась. |
| `in_progress` | Patch исполняется сейчас. |
| `blocked` | Patch не может двигаться без закрытия зависимости или снятия риска. |
| `implemented` | Изменения внесены, но verification или evidence ещё не завершены. |
| `verified` | Patch подтверждён требуемыми проверками и evidence. |
| `deferred` | Patch осознанно отложен в пользу более приоритетного execution horizon. |

### Confidence / Evidence Status
| Status | Meaning |
|---|---|
| `doc_only` | Тема описана, но не подтверждена кодом. |
| `code_present` | Код существует, но test/runtime evidence ещё недостаточны. |
| `tested` | Есть код и релевантные тесты. |
| `runtime_verified` | Есть код, тесты и подтверждённое поведение на runtime boundary. |

## Priority Vocabulary
| Priority | Meaning |
|---|---|
| `P0` | Критично для product spine и ближайшего execution continuity. |
| `P1` | Следующий важный слой после P0. |
| `P2` | Значимо, но не должно обгонять активный foundation. |
| `P3` | Дальний горизонт или controlled expansion. |

### Execution Urgency
| Urgency | Meaning |
|---|---|
| `urgent` | Непосредственно влияет на текущий delivery window. |
| `important` | Нужен в ближайшем цикле, но не раньше urgent workstreams. |
| `later` | Осознанно отложен. |

## Strategic Epics Register
| Epic ID | Epic Name | Horizon | Priority | Current Status | Current Iteration Alignment | Depends On | Governing Docs | ADR Links | Short Goal | Exit Criteria | Current Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EP-001 | App/Application Shell Completion | strategic | P0 | `done` | Iteration 1 | ORM/repositories/UoW baseline | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `docs/ARCHITECTURE.md`, `README.md` | ADR-001, ADR-003, ADR-005 | Довести shell приложения до устойчивого runnable baseline. | App стартует, DI wiring работает, API shell и health/readiness проходят, docs синхронизированы. | После PROMPT 8 shell runnable; основной риск ушёл в hardening и completeness. |
| EP-002 | Service Layer Completion | strategic | P0 | `active` | Iteration 1–2 | EP-001 | `docs/GAP_ANALYSIS.md`, `docs/ARCHITECTURE.md`, `context_synthesis.md` | ADR-003, ADR-004, ADR-005 | Закрыть неполные application/services flows поверх собранной HTTP boundary. | `course`, `learning_state`, `analytics` и соседние workflows больше не являются stub/partial, поведение закреплено тестами. | Стратегически остаётся active, хотя тактический immediate focus смещён на hardening/alignment. |
| EP-003 | API Truth & Behavioural Testing | strategic | P0 | `active` | Iteration 1–2 | EP-001 | `docs/GAP_ANALYSIS.md`, `docs/ROADMAP.md`, `README.md` | ADR-003, ADR-004 | Расширить confidence от smoke до поведенческой уверенности на HTTP boundary. | Happy path, failure path, auth/dependency wiring, publish/review invariants и transaction behaviour подтверждены API-level tests. | Smoke уже есть, но coverage пока минимальный. |
| EP-004 | Review / Governance Hardening | strategic | P0 | `active` | Iteration 1–2 | EP-001, EP-002, EP-003 | `docs/ARCHITECTURE.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-004, ADR-003 | Усилить mandatory review gates, version snapshots и audit discipline. | Publish невозможен в обход review/version/audit, правила покрыты behavioural tests. | Уже есть baseline, но нужен policy-grade hardening. |
| EP-005 | Learning State / SRS | strategic | P1 | `active` | Iteration 2 | EP-002, EP-003 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-003, ADR-005 | Сделать repeatable learning loop: events, state, next actions, SRS queue. | `learning_state`, `learning_event`, `srs_card` работают как application loop, а не как schema presence. | Активирован после trustworthy shell и запуска первого student surface. |
| EP-006 | Course / Cohort / Admin Operations | strategic | P1 | `planned` | Iteration 3 | EP-002, EP-003, EP-013 | `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, `context_synthesis.md` | ADR-005, ADR-003 | Довести course/cohort/admin surfaces до operational readiness. | Course/cohort/admin APIs и UX surfaces покрывают рабочие сценарии, а не только shell operations. | Не должен обгонять P0 hardening. |
| EP-007 | Hebrew NLP Core Runtime | strategic | P1 | `planned` | Iteration 4 | EP-002, EP-003, EP-004, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `context_synthesis.md` | ADR-001, ADR-002 | Реализовать отдельный Hebrew NLP runtime слой за чёткой boundary. | Runtime adapters для morphology/lemma/nikud/ambiguity существуют, проходят quality gates и не ломают review spine. | Осознанно не активен сейчас. |
| EP-008 | Document Pipeline Runtime | strategic | P1 | `planned` | Iteration 4 | EP-002, EP-003, EP-004, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-003 | Реализовать ingest/OCR/layout/segmentation runtime. | Документ превращается в package через runtime pipeline с evidence и quality gates. | Нельзя активировать раньше trustworthy shell. |
| EP-009 | Evaluation / Quality Gates Harness | strategic | P1 | `planned` | Iteration 4 | EP-003, EP-004, EP-007, EP-008 | `docs/ROADMAP.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `context_synthesis.md` | ADR-001, ADR-002, ADR-004 | Ввести measurable Hebrew-first quality gates. | Golden sets, regression gates и quality evidence встроены в release discipline. | Пока нет active runtime adapters, эпик остаётся planned. |
| EP-010 | Search / Retrieval Hardening | strategic | P2 | `planned` | Iteration 3–4 | EP-002, EP-003, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-003 | Усилить indexing, traces, query correctness и retrieval trust. | Search/retrieval перестают быть schema-only и получают repeatable behavioural coverage и UX-safe surfaces. | Нужен после укрепления service/API baseline. |
| EP-011 | Speech / Provider Router / Enterprise Expansion | strategic | P3 | `planned` | Iteration 5 | EP-002, EP-003, EP-007, EP-008, EP-009, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-002 | Добавить speech, provider routing и enterprise operational envelope. | Speech/provider runtime существует без обхода observability, quota и architecture boundaries. | Явно не active до закрытия foundation и Hebrew runtime. |
| EP-012 | Operational Hardening (bootstrap, migrations, CI discipline) | strategic | P0 | `active` | Iteration 1–2 | EP-001, EP-003 | `docs/GAP_ANALYSIS.md`, `README.md`, `docs/SETUP_GUIDE.md` | ADR-001 | Сделать startup/bootstrap/migrations discipline repeatable и управляемой. | Bootstrap не конфликтует с Alembic, migration flow repeatable, merge gate устойчив и воспроизводим. | Bootstrap policy переведена на explicit mode (`alembic`/`metadata`), дальше нужен расширенный migration reset workflow. |
| EP-013 | UI/UX & Workspace Delivery | strategic | P0 | `active` | Iteration 1–3 | EP-001, EP-002, EP-003, EP-012 | `context_synthesis.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `docs/UI_UX_EXECUTION_PLAN.md` | ADR-001, ADR-003, ADR-004, ADR-005 | Перевести role-based workspaces, object-centric IA и Hebrew-first interaction model из стратегии в управляемый delivery track. | Workspace inventory, navigation model, Hebrew-first interaction rules, premium surface contracts, UI/API alignment и UX evidence model явно определены и встроены в execution control plane. | Активен как UX architecture/control-plane workstream; реальная surface implementation не должна обгонять service/API hardening. |

## Current Active Epics
- `EP-002` Service Layer Completion
  Причина: неполный service layer остаётся главным engineering risk.
- `EP-003` API Truth & Behavioural Testing
  Причина: smoke уже есть, но нужен следующий слой доверия на HTTP boundary.
- `EP-004` Review / Governance Hardening
  Причина: mandatory review/version/audit должны быть подтверждены behavioural evidence.
- `EP-012` Operational Hardening
  Причина: startup/bootstrap/migration discipline ещё нестабильны.
- `EP-013` UI/UX & Workspace Delivery
  Причина: без явного UX execution track проект уходит в backend-first drift, хотя workspace logic уже P0-governing.
- `EP-005` Learning State / SRS
  Причина: после запуска первого student surface следующий узкий delivery-window теперь в repeatable learning loop.

## Current Delivery Window
- **Window name:** Trustworthy Shell + Workspace Delivery Baseline
- **Primary objective:** не расширять NLP/speech/runtime perimeter, а довести shell до trustworthy состояния и параллельно зафиксировать UI/UX architecture как delivery track.
- **Planning note:** tactical immediate focus может меняться между hardening-alignment окнами, но strategic service completeness остаётся незавершённой до закрытия полного EP-002 scope.
- **Active workstreams:**
  - service completeness;
  - API behavioural coverage;
  - review/governance hardening;
  - bootstrap/migration discipline;
  - workspace contracts, navigation model, Hebrew-first interaction rules и repeatable learning loop.

## Next Up
- `EP-013` Surface hardening and richer shells
  Следующий UX слой: richer provenance/confidence depth и deeper operational panels без backend-only drift.
- `EP-013` Provenance / confidence panels
  Следующий premium trust layer должен усиливать explainability поверх уже stitched shells.
- `EP-006` Course / Cohort / Admin Operations
  После service/API hardening можно расширять operational surfaces.
- `EP-010` Search / Retrieval Hardening
  После укрепления shell и сервисов можно переходить к correctness/perf-trust для retrieval.

## Blocked / At Risk
- `EP-007` Hebrew NLP Core Runtime
  Заблокирован dependency order: нельзя начинать runtime NLP раньше trustworthy publish/review/application spine.
- `EP-008` Document Pipeline Runtime
  Заблокирован по той же причине и по отсутствию quality harness.
- `EP-011` Speech / Provider Router / Enterprise Expansion
  Заблокирован до service/API hardening и до появления зрелого evidence model.
- `EP-012` Operational Hardening
  Текущий риск: остался процессный drift при ручном reset локальной БД; конфликт `create_all` vs Alembic уже снят.
- `EP-013` UI/UX & Workspace Delivery
  Риск: under-specification или premature visual/frontend drift. Нужна дисциплина “contracts before polish”.

## Operational Patch Register
| Patch ID | Epic ID | Patch Title | Scope Type | Status | Owner | Depends On | Files / Surfaces | Acceptance / DoD | Evidence Expected | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| PATCH-021 | EP-012 | Reconcile dev bootstrap with Alembic ownership | foundation | `verified` | `unassigned` | EP-001 | `app/app_factory.py`, `infra/db/bootstrap.py`, `app/config.py`, `docs/SETUP_GUIDE.md`, `README.md`, `.env.example` | Dev startup не создаёт schema в обход Alembic; documented local bootstrap path единственный и repeatable. | `tested`, `runtime_verified` | Введён explicit bootstrap mode (`APP_DB_BOOTSTRAP_MODE`) и default Alembic ownership. |
| PATCH-022 | EP-012 | Migration discipline and local database reset rules | docs | `verified` | `unassigned` | PATCH-021 | `docs/SETUP_GUIDE.md`, `README.md`, `docs/EPIC_PATCH_REGISTER.md`, `scripts/migration_smoke.ps1` | У проекта есть однозначный local workflow: fresh DB, stamp, reset, upgrade. | `doc_only`, `tested`, `runtime_verified` | Добавлены явные PowerShell-команды `reset/stamp/rebuild` и автоматизированный `migration_smoke.ps1` с dirty-drift recovery. |
| PATCH-023 | EP-003 | Expand health/readiness/startup behavioural tests | tests | `verified` | `unassigned` | EP-001 | `tests/integration/test_api_smoke.py`, `api/v1/health.py`, `app/app_factory.py` | Проверяются startup/shutdown, readiness semantics, wiring failures и migration-aware startup behaviour. | `tested`, `runtime_verified` | Добавлены schema-aware readiness checks и негативный тест `503` при отсутствующей схеме. |
| PATCH-024 | EP-003 | API auth/dependency behavioural coverage | tests | `verified` | `unassigned` | EP-001 | `api/v1/dependencies.py`, `api/v1/*`, `tests/integration/` | Header-based auth skeleton имеет позитивные и негативные behavioural tests на mismatch/required actor. | `tested` | Добавлены проверка `401` и отдельный behavioural тест `403` на actor mismatch. |
| PATCH-025 | EP-002 | Course service completion beyond shell CRUD | core | `verified` | `unassigned` | EP-001, EP-003 | `app/services/course_service.py`, `api/v1/courses.py`, `tests/integration/` | Course flows поддерживают operational invariants, а не только create/list/detail. | `tested`, `runtime_verified` | Добавлены lifecycle transitions (`draft -> active -> archived`), owner-based status governance и API behavioural coverage. |
| PATCH-026 | EP-002 | Learning state service implementation and orchestration | core | `verified` | `unassigned` | EP-001, EP-003 | `app/services/learning_state_service.py`, `api/v1/readings.py`, `tests/integration/` | `learning_state` перестаёт быть schema-only и получает real application behaviour. | `tested`, `runtime_verified` | Добавлены progress orchestration, event logging и API behavioural coverage (`progress/events/state`). |
| PATCH-027 | EP-002 | Analytics service baseline without scope creep | core | `verified` | `unassigned` | EP-001, EP-003 | `app/services/analytics_service.py`, `api/v1/analytics.py`, `tests/integration/` | Analytics получает minimal operational baseline без premature dashboard expansion. | `tested`, `runtime_verified` | Реализован event-driven metrics baseline (completion rate, event counts, recommendation dynamics, active learners, rejected updates) с authoritative source list. |
| PATCH-028 | EP-004 | Review decision, snapshot and publish invariants tests | tests | `verified` | `unassigned` | EP-003 | `app/services/review_service.py`, `app/services/assignment_service.py`, `infra/db/repositories/review_repository.py`, `tests/integration/` | Review/assign/publish path покрыт happy/failure cases и не допускает bypass of review/version rules. | `tested`, `runtime_verified` | Добавлены проверки assigned-reviewer invariant, decision enum и publish gate после review approval. |
| PATCH-029 | EP-004 | Audit event coverage for governance-critical paths | hardening | `verified` | `unassigned` | PATCH-028 | `app/services/review_service.py`, `app/services/assignment_service.py`, `infra/db/repositories/review_repository.py`, `tests/integration/` | Governance-critical transitions оставляют проверяемый audit trail. | `tested`, `runtime_verified` | Audit покрывает create/assign/decision/publish; зафиксированы устойчивые audit IDs. |
| PATCH-030 | EP-003 | Reading/package/glossary API behavioural matrix | tests | `verified` | `unassigned` | EP-001 | `api/v1/readings.py`, `api/v1/packages.py`, `api/v1/glossary.py`, `tests/integration/` | Endpoint matrix покрывает success/failure/not-found/forbidden and payload boundary behaviour. | `tested`, `runtime_verified` | Добавлены matrix-тесты для forbidden/not-found/payload boundary/cross-entity consistency. |
| PATCH-031 | EP-012 | Query/index tuning groundwork for inbox and list views | perf | `verified` | `unassigned` | EP-003 | `infra/db/repositories/*`, `alembic/versions/*`, `tests/integration/` | Определены query hotspots, добавлены нужные indexes, не сломана correctness baseline. | `tested`, `runtime_verified` | Добавлены targeted indexes для inbox/list/history workloads и выровнено deterministic ordering в list-queries; Alembic smoke на чистой SQLite проходит до `head`. |
| PATCH-034 | EP-013 | Workspace inventory and screen map baseline | foundation | `verified` | `unassigned` | EP-001 | `docs/UI_UX_EXECUTION_PLAN.md`, `docs/EPIC_PATCH_REGISTER.md`, `docs/ARCHITECTURE.md` | Student, Teacher, Reviewer, Course/Admin, Shared surfaces описаны как delivery surfaces с P0/P1/P2 inventory. | `doc_only` | Закрыт на уровне control-plane docs; surface implementation остаётся отдельным горизонтом. |
| PATCH-035 | EP-013 | Role-based workspace contracts | core | `verified` | `unassigned` | PATCH-034, EP-002 | `docs/UI_UX_EXECUTION_PLAN.md`, `docs/ARCHITECTURE.md`, `context_synthesis.md` | Для каждой роли определены core objects, primary actions, blocked actions и expected evidence. | `doc_only` | Закрыт документно, но должен позже перейти в surface/API validation. |
| PATCH-036 | EP-013 | Object-centric navigation model and deep-linking rules | core | `verified` | `unassigned` | PATCH-034 | `docs/UI_UX_EXECUTION_PLAN.md`, `docs/ARCHITECTURE.md`, ADR-005 surfaces | Навигация формализована как `content -> linguistic -> pedagogical -> assignment -> review -> analytics`, а не menu-only. | `doc_only` | Governing model зафиксирован; implementation later. |
| PATCH-037 | EP-013 | Hebrew-first interaction primitives | foundation | `verified` | `unassigned` | PATCH-034 | `docs/UI_UX_EXECUTION_PLAN.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md` | RTL/LTR, nikud, ambiguity, mixed-script, split-view и provenance rules собраны в единый interaction contract. | `doc_only` | Теперь это execution-controlled rule set, а не scattered guidance. |
| PATCH-038 | EP-013 | Premium reading workspace UX contract | core | `implemented` | `unassigned` | PATCH-035, PATCH-037, EP-002 | `docs/UI_UX_EXECUTION_PLAN.md`, `api/v1/readings.py`, `app/services/content_package_service.py` | Reading workspace имеет ясные panes, actions, state model и payload expectations. | `doc_only`, `code_present` | Зафиксирован workflow-contract `ContentPackage -> TextUnit -> Token/Lemma -> Assignment/LearningState`; дальше нужен API contract verification. |
| PATCH-039 | EP-013 | Premium teacher authoring workspace UX contract | core | `verified` | `unassigned` | PATCH-035, PATCH-037, EP-002, EP-003 | `docs/UI_UX_EXECUTION_PLAN.md`, `api/v1/packages.py`, `api/v1/glossary.py`, relevant services | Teacher authoring flow описан как deterministic workspace, не как generic CRUD surface. | `tested`, `runtime_verified` | Добавлен runtime endpoint `GET /api/v1/packages/{package_id}/authoring-context`; verified через integration tests по source state / glossary readiness / publish prerequisites. |
| PATCH-040 | EP-013 | Premium review/governance workspace UX contract | core | `verified` | `unassigned` | PATCH-035, PATCH-037, EP-004 | `docs/UI_UX_EXECUTION_PLAN.md`, `api/v1/review.py`, relevant services | Review workspace показывает version/review/provenance/audit как first-class operational surfaces. | `tested`, `runtime_verified` | Добавлен runtime endpoint `GET /api/v1/review/bundles/{bundle_id}/context`; verified через integration tests по version lineage / decision preconditions / audit metadata. |
| PATCH-041 | EP-013 | UI/API payload contract alignment | hardening | `verified` | `unassigned` | PATCH-038, PATCH-039, PATCH-040, EP-003 | `docs/UI_UX_EXECUTION_PLAN.md`, `docs/GAP_ANALYSIS.md`, `api/v1/*`, DTO surfaces, `tests/integration/test_api_smoke.py` | Для ключевых surfaces определено, какие payload contracts нужны already now и чего в current API ещё не хватает. | `doc_only`, `tested`, `runtime_verified` | Добавлена runtime verification reading-workspace payload contract (package/units/progress/events). |
| PATCH-042 | EP-013 | Empty/loading/error/review states matrix | tests | `verified` | `unassigned` | PATCH-038, PATCH-039, PATCH-040 | `docs/UI_UX_EXECUTION_PLAN.md`, `docs/GAP_ANALYSIS.md`, future tests | Для P0 surfaces определены non-happy-path states и evidence expectations. | `doc_only` | Matrix добавлен в canonical UX execution doc. |
| PATCH-043 | EP-013 | UX acceptance and verification matrix | tests | `verified` | `unassigned` | PATCH-041, PATCH-042 | `docs/UI_UX_EXECUTION_PLAN.md`, `docs/EPIC_PATCH_REGISTER.md` | Для UI/UX delivery задана связь между `doc_only`, `code_present`, `tested`, `runtime_verified`. | `doc_only`, `tested` | Делает UX delivery measurable уже на control-plane уровне. |
| PATCH-044 | EP-013 | Student Reading Workspace production vertical slice | core | `verified` | `unassigned` | PATCH-038, PATCH-041, EP-001, EP-002, EP-003, EP-012 | `app/presentation/*`, `app/templates/*`, `app/static/*`, `app/services/student_workspace_service.py`, `tests/integration/` | Первый real production surface доступен как student home + reading workspace с split-view, progress continuity, package/review visibility и honest empty/error states. | `code_present`, `tested`, `runtime_verified` | Реализован server-rendered workspace без отдельного frontend stack; HTML surface и honest non-happy paths подтверждены integration tests. |
| PATCH-045 | EP-013 | Teacher Authoring Workspace production shell | core | `verified` | `unassigned` | PATCH-039, PATCH-041, PATCH-044, PATCH-032 | `app/presentation/teacher_workspace.py`, `app/templates/teacher_*.html`, `app/services/teacher_workspace_service.py`, `tests/integration/` | Teacher получает production shell с import/package creation, authoring context, glossary readiness, publish blockers и honest permission/error states. | `code_present`, `tested`, `runtime_verified` | Реализован server-rendered teacher home + package workspace поверх verified authoring-context contracts, без premature frontend stack. |
| PATCH-046 | EP-013 | Reviewer / Governance Workspace production shell | core | `verified` | `unassigned` | PATCH-040, PATCH-041, PATCH-045 | `app/presentation/reviewer_workspace.py`, `app/templates/reviewer_*.html`, `app/services/reviewer_workspace_service.py`, `tests/integration/` | Reviewer получает production shell с inbox, bundle context, decision block, consequence preview, audit context и honest permission/error states. | `code_present`, `tested`, `runtime_verified` | Реализован server-rendered reviewer home + governance bundle workspace поверх verified reviewer-context contracts. |
| PATCH-047 | EP-002 | Cross-role lifecycle visibility hardening | hardening | `verified` | `unassigned` | PATCH-045, PATCH-046, PATCH-032 | `app/services/package_lifecycle_service.py`, existing workspace services/templates, `tests/integration/` | Teacher, reviewer и student surfaces показывают единый package-level lifecycle summary: review status, publish consequence, assignment reach и learner feedback loop. | `code_present`, `tested`, `runtime_verified` | Не создаёт новый shell; сшивает уже существующие role-based contours в общую operational system. |
| PATCH-032 | EP-005 | SRS queue and next-action baseline | core | `verified` | `unassigned` | PATCH-026 | `app/services/learning_state_service.py`, `infra/db/repositories/learning_repository.py`, `tests/integration/` | SRS и next actions появляются как repeatable loop. | `tested`, `runtime_verified` | `srs_card` queue теперь участвует в learner-facing continuity; due queue, review action и next-action resolution подтверждены integration tests без drift между state и event log. |
| PATCH-033 | EP-006 | Cohort/admin operational APIs | core | `deferred` | `unassigned` | PATCH-025, PATCH-024, PATCH-035 | `api/v1/courses.py`, future admin surfaces, `tests/integration/` | Course/cohort/admin operations выходят за рамки shell CRUD и получают ясные workspace contracts. | `tested`, `runtime_verified` | Не активировать, пока service completeness ещё не закрыт. |

## Evidence Model
| Evidence Type | Meaning | Required For |
|---|---|---|
| Code diff present | Изменения реально присутствуют в репозитории. | Любой patch минимум уровня `implemented`. |
| Tests added/updated | Есть новые или скорректированные tests под поведение patch. | `tests`, `core`, `hardening`, `perf`. |
| Pytest green | Релевантный pytest suite проходит. | Patch `verified`, Epic `done`/`verified`. |
| Runtime import green | Критический import chain проходит. | App/bootstrap patches. |
| App startup green | Приложение стартует без runtime failure. | EP-001, EP-003, EP-012. |
| Smoke/API behaviour verified | HTTP boundary подтверждён реальными запросами и behavioural checks. | EP-003, EP-004, EP-005, EP-006. |
| UX contract documented | Workspace map, navigation model и interaction rules формализованы в canonical docs. | EP-013 foundation patches. |
| Docs updated | Source-of-truth docs отражают новый baseline. | Любой patch, меняющий baseline. |
| ADR updated if boundary changed | Архитектурное решение обновлено, если изменилась boundary. | Любой patch, меняющий service boundaries или architectural laws. |

## Update Protocol
1. При открытии нового epic:
   - создать `Epic ID`;
   - добавить его в Strategic Epics Register;
   - указать iteration alignment, dependencies, governing docs и exit criteria.
2. При старте patch:
   - добавить или обновить строку в Operational Patch Register;
   - перевести статус в `in_progress`;
   - связать patch с конкретным `Epic ID`.
3. Когда patch закончен кодом, но ещё не verified:
   - перевести статус в `implemented`;
   - заполнить expected evidence.
4. Когда patch прошёл релевантные проверки:
   - перевести статус в `verified`;
   - синхронизировать source-of-truth docs при необходимости.
5. Epic переводится в `done`, когда обязательные patches реализованы, но verification рамка ещё не завершена полностью.
6. Epic переводится в `verified`, когда exit criteria закрыты кодом, тестами, runtime evidence и документами.
7. Если меняется workspace logic, navigation model или interaction rules:
   - обновить `docs/UI_UX_EXECUTION_PLAN.md`;
   - проверить `docs/ARCHITECTURE.md`;
   - проверить `docs/GAP_ANALYSIS.md`;
   - обновить README/document map при изменении baseline.

## Current Snapshot (post-PROMPT 8)
- **Runnable now**
  Alembic baseline, FastAPI shell, DI/bootstrap, `app/main.py`, health/readiness endpoints, базовые content/review/assignment/course surfaces, API smoke, student/teacher/reviewer server-rendered workspaces.
- **Verified now**
  Async repositories/UoW integration tests, API smoke tests, runtime import, app startup, schema-aware health/readiness, auth mismatch tests, course lifecycle/governance behavioural tests, learning progress/events behavioural tests, event-driven analytics behavioural tests, reading/package/glossary behavioural matrix, review/publish invariants, audit trail coverage, query/index tuning groundwork, Student Reading Workspace slice (`PATCH-044`), SRS queue baseline (`PATCH-032`), Teacher Authoring Workspace shell (`PATCH-045`), Reviewer/Governance Workspace shell (`PATCH-046`), Cross-role lifecycle visibility hardening (`PATCH-047`), lint and format checks.
- **Incomplete now**
  Service completeness beyond current baseline, behavioural API coverage beyond smoke, bootstrap/migration hardening, richer multi-role shell depth, provenance/confidence depth, analytics completeness, real NLP/document pipeline/speech/provider router runtime.
- **UI/UX state now**
  Workspace strategy и Hebrew-first interaction logic уже governing; student, teacher и reviewer production slices stitched общей lifecycle visibility, следующий слой теперь в richer premium depth.
- **Immediate focus**
  Углублять surface hardening и richer shells над уже stitched student/teacher/reviewer production contours.

Этот snapshot должен оставаться согласованным с `README.md`, `docs/GAP_ANALYSIS.md`, `docs/ARCHITECTURE.md` и `docs/UI_UX_EXECUTION_PLAN.md`.

## Dependency Rules
- Нельзя стартовать Hebrew NLP runtime (`EP-007`) до стабилизации publish/review/application spine (`EP-002`, `EP-003`, `EP-004`, `EP-012`) и без UX-safe contract framing (`EP-013`).
- Нельзя расширять speech/provider router (`EP-011`) раньше service/API hardening и без evidence-driven operational baseline.
- Сначала trustworthy shell, потом premium differentiators.
- Architectural laws из `context_synthesis.md`, `docs/ARCHITECTURE.md` и ADR обязательны, а не рекомендательны.
- Нельзя обходить ADR-004: publish flows не должны обходить review/version/audit discipline.
- Нельзя нарушать ADR-002: Hebrew NLP runtime должен оставаться отдельным слоем, а не расползаться по FastAPI routes и application shell.
- Нельзя размывать ADR-003: `ContentPackage` остаётся первичным aggregate в content spine.
- Нельзя размывать ADR-005: role-specific/object-centric IA остаётся governing rule для surface expansion.
- Нельзя уходить в visual polish или disconnected frontend strategy раньше service/API truth и workspace contract discipline.

## Merge-Gate Reminder
Минимум для перевода patch в `verified`:
- `pytest` green по релевантному scope;
- `ruff check .` green;
- `ruff format --check .` green;
- runtime import/app startup green для app-impacting patches;
- smoke/API behavioural verification для HTTP-facing patches;
- `.\scripts\migration_smoke.ps1` green для migration-impacting patches;
- документация baseline синхронизирована;
- для UX/control-plane patches: workspace contract docs и acceptance framing синхронизированы.

При изменении baseline должны быть проверены и при необходимости обновлены:
- `README.md`
- `docs/GAP_ANALYSIS.md`
- `docs/ARCHITECTURE.md`
- `docs/ROADMAP.md`
- `docs/UI_UX_EXECUTION_PLAN.md`
- `docs/SETUP_GUIDE.md` при изменении runnable framing
- соответствующий ADR, если изменена архитектурная граница.
