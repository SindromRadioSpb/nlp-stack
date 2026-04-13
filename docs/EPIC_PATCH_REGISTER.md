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
- `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md` отвечает за implementation-facing module/screen blueprint: modules, screens, priorities, dependency matrix и integration hooks.
- `docs/NLP_PIPELINE_SPEECH_STACK_PREP.md` отвечает за prep-only stack registry: adapter families, optional dependency groups, capability flags и prep smoke path.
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
| EP-006 | Course / Cohort / Admin Operations | strategic | P1 | `active` | Iteration 3 | EP-002, EP-003, EP-013 | `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, `context_synthesis.md` | ADR-005, ADR-003 | Довести course/cohort/admin surfaces до operational readiness. | Course/cohort/admin APIs и UX surfaces покрывают рабочие сценарии, а не только shell operations. | Institutional API + workspace baseline уже реализованы; дальше остаётся depth, not absence. |
| EP-007 | Hebrew NLP Core Runtime | strategic | P1 | `planned` | Iteration 4 | EP-002, EP-003, EP-004, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `context_synthesis.md` | ADR-001, ADR-002 | Реализовать отдельный Hebrew NLP runtime слой за чёткой boundary. | Runtime adapters для morphology/lemma/nikud/ambiguity существуют, проходят quality gates и не ломают review spine. | Осознанно не активен сейчас. |
| EP-008 | Document Pipeline Runtime | strategic | P1 | `planned` | Iteration 4 | EP-002, EP-003, EP-004, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-003 | Реализовать ingest/OCR/layout/segmentation runtime. | Документ превращается в package через runtime pipeline с evidence и quality gates. | Нельзя активировать раньше trustworthy shell. |
| EP-009 | Evaluation / Quality Gates Harness | strategic | P1 | `active` | Iteration 3–4 | EP-003, EP-004, EP-007, EP-008 | `docs/ROADMAP.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `context_synthesis.md` | ADR-001, ADR-002, ADR-004 | Ввести measurable Hebrew-first quality gates. | Golden sets, regression gates и quality evidence встроены в release discipline. | Active only as preparation slice for current mainline; future Hebrew runtime gates remain inactive. |
| EP-010 | Search / Retrieval Hardening | strategic | P2 | `active` | Iteration 3–4 | EP-002, EP-003, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-003 | Усилить indexing, traces, query correctness и retrieval trust. | Search/retrieval перестают быть schema-only и получают repeatable behavioural coverage и UX-safe surfaces. | Deterministic lexical retrieval baseline, traces and shared search surface are now implemented; deeper retrieval maturity remains. |
| EP-011 | Speech / Provider Router / Enterprise Expansion | strategic | P3 | `planned` | Iteration 5 | EP-002, EP-003, EP-007, EP-008, EP-009, EP-013 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-002 | Добавить speech, provider routing и enterprise operational envelope. | Speech/provider runtime существует без обхода observability, quota и architecture boundaries. | Явно не active до закрытия foundation и Hebrew runtime. |
| EP-012 | Operational Hardening (bootstrap, migrations, CI discipline) | strategic | P0 | `active` | Iteration 1–2 | EP-001, EP-003 | `docs/GAP_ANALYSIS.md`, `README.md`, `docs/SETUP_GUIDE.md` | ADR-001 | Сделать startup/bootstrap/migrations discipline repeatable и управляемой. | Bootstrap не конфликтует с Alembic, migration flow repeatable, merge gate устойчив и воспроизводим. | Bootstrap policy переведена на explicit mode (`alembic`/`metadata`), дальше нужен расширенный migration reset workflow. |
| EP-013 | UI/UX & Workspace Delivery | strategic | P0 | `active` | Iteration 1–3 | EP-001, EP-002, EP-003, EP-012 | `context_synthesis.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `docs/UI_UX_EXECUTION_PLAN.md`, `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md` | ADR-001, ADR-003, ADR-004, ADR-005 | Перевести role-based workspaces, object-centric IA и Hebrew-first interaction model из стратегии в управляемый delivery track. | Workspace inventory, navigation model, Hebrew-first interaction rules, premium surface contracts, UI/API alignment, module/screen blueprint и UX evidence model явно определены и встроены в execution control plane. | Активен как UX architecture/control-plane workstream; blueprint теперь зафиксирован как handoff-слой между research и implementation. |

## Current Active Epics
- `EP-002` Service Layer Completion
  Причина: неполный service layer остаётся главным engineering risk.
- `EP-003` API Truth & Behavioural Testing
  Причина: smoke уже есть, но нужен следующий слой доверия на HTTP boundary.
- `EP-004` Review / Governance Hardening
  Причина: mandatory review/version/audit должны быть подтверждены behavioural evidence.
- `EP-006` Course / Cohort / Admin Operations
  Причина: institutional breadth теперь runtime-backed и требует дальнейшего operational deepening.
- `EP-009` Evaluation / Quality Gates Harness
  Причина: current-mainline prep slice уже активен, но full Hebrew runtime quality layer ещё не активирован.
- `EP-010` Search / Retrieval Hardening
  Причина: retrieval/search уже стал отдельным runtime trust layer и требует дальнейшей maturity.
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
  - institutional breadth over course/cohort/admin/library operations;
  - deterministic retrieval/search trust layer with shared search surface;
  - evaluation/evidence preparation before Hebrew runtime activation;
  - keep current shell and merge discipline stable while expanding institutional breadth;
  - lock implementation-facing UI/UX blueprint before large-scale UI buildout;
  - materialize prep-only stack registry for Hebrew NLP, document pipeline, speech, retrieval and integration adapters.

## Next Up
- `EP-006` Course / Cohort / Admin Operations
  Следующий шаг внутри эпика: deeper institutional operational maturity, а не просто наличие routes/surfaces.
- `EP-010` Search / Retrieval Hardening
  Следующий шаг внутри эпика: relevance depth, richer context panels and stronger evidence over current lexical baseline.
- `EP-009` Evaluation / Quality Gates Harness
  Следующий шаг внутри эпика: expand current prep slice without pretending that runtime Hebrew adapters are already active.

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
| PATCH-048 | EP-013 | Surface-state runtime hardening across student teacher and reviewer shells | hardening | `verified` | `unassigned` | PATCH-044, PATCH-045, PATCH-046, PATCH-047 | `app/dto/workspace.py`, workspace services/presentation/templates, `tests/integration/test_workspace_nonhappy_paths.py` | Non-happy-path states больше не implicit-only: availability, blocked reasons, empty/error/review semantics явно выражены на runtime boundary. | `code_present`, `tested`, `runtime_verified` | Student unavailable states now distinguish not published vs review blocked; teacher/reviewer shells render operationally honest states. |
| PATCH-049 | EP-013 | Deeper operational side panels over stitched package lifecycle summary | core | `verified` | `unassigned` | PATCH-047 | `app/services/package_lifecycle_service.py`, workspace services/templates, review/assignment repositories, `tests/integration/test_workspace_operational_panels.py` | Lifecycle summary стал operational depth layer: publish readiness, assignment reach, learner uptake, freshness and stale dependency hints now visible per role. | `code_present`, `tested`, `runtime_verified` | Deeper panels reuse existing shells and do not create shell sprawl. |
| PATCH-050 | EP-013 | Provenance and operational confidence panels to role-based shells | core | `verified` | `unassigned` | PATCH-048, PATCH-049 | `app/dto/workspace.py`, `app/services/package_lifecycle_service.py`, existing shell templates, `tests/integration/test_workspace_provenance_confidence.py` | Teacher/reviewer/student shells expose operational trust markers and provenance references without pretending that Hebrew NLP confidence already exists. | `code_present`, `tested`, `runtime_verified` | Confidence stays operational: reviewed/publishable/fresh/audit-complete/glossary-ready, not faux ML probabilities. |
| PATCH-051 | EP-003 | Behavioural regression expansion for non-happy paths and governance drift | tests | `verified` | `unassigned` | PATCH-048, PATCH-049, PATCH-050 | `tests/integration/test_workspace_nonhappy_paths.py`, `tests/integration/test_workspace_operational_panels.py`, `tests/integration/test_workspace_provenance_confidence.py`, `tests/integration/test_governance_regression.py` | Key shell states, stale relations, incomplete audit evidence and role-boundary regressions are caught automatically. | `tested`, `runtime_verified` | Regression matrix now covers blocked/missing/stale/incomplete-audit scenarios beyond smoke. |
| PATCH-052 | EP-002 | Service continuity hardening for workspace-facing orchestration | hardening | `verified` | `unassigned` | PATCH-032, PATCH-047, PATCH-049 | `app/services/learning_state_service.py`, `app/services/analytics_service.py`, `app/services/package_lifecycle_service.py`, workspace services | Student next-action semantics and teacher uptake summary are stronger and less duplicated across shells. | `code_present`, `tested`, `runtime_verified` | Hardens current shells only; does not introduce new course/admin or NLP boundaries. |
| PATCH-053 | EP-012 | Merge ritual hardening and repeatable quality gate | hardening | `verified` | `unassigned` | PATCH-022, PATCH-051 | `scripts/quality_gate.ps1`, `scripts/migration_smoke.ps1`, `README.md`, `docs/SETUP_GUIDE.md` | There is one canonical PowerShell gate for lint, format, regression suite, migration smoke, manual QA seed and runtime import smoke. | `code_present`, `tested`, `runtime_verified` | Merge discipline is now scripted and documented, not memory-only. |
| PATCH-054 | EP-012 | Observability and evidence groundwork for trust-sensitive workspace flows | hardening | `verified` | `unassigned` | PATCH-048, PATCH-049, PATCH-050 | `api/v1/middleware.py`, `app/app_factory.py`, `app/services/package_lifecycle_service.py`, workspace templates | Workspace requests carry trace ids, lifecycle/provenance build paths are loggable and current trust-sensitive shell paths are diagnosable. | `code_present`, `tested`, `runtime_verified` | Lightweight evidence groundwork only; not a dashboard or full EP-009 activation. |
| PATCH-055 | EP-012 | Deterministic manual QA fixtures and seed artifacts | tests | `verified` | `unassigned` | PATCH-053, PATCH-054 | `scripts/seed_workspace_manual_qa.ps1`, `scripts/seed_workspace_manual_qa.py`, `docs/MANUAL_QA_FIXTURES.md` | One repeatable command recreates real student/teacher/reviewer fixtures for available, blocked, stale and incomplete-audit scenarios. | `code_present`, `runtime_verified` | Seed path is reset-first for SQLite dev baseline and is part of ongoing manual acceptance. |
| PATCH-056 | EP-012 | Full docs sync and modernization track traceability | docs | `verified` | `unassigned` | PATCH-048, PATCH-049, PATCH-050, PATCH-053, PATCH-055 | `README.md`, `docs/GAP_ANALYSIS.md`, `docs/ARCHITECTURE.md`, `docs/UI_UX_EXECUTION_PLAN.md`, `docs/ROADMAP.md`, `docs/SETUP_GUIDE.md`, `docs/AI_NLP_MODERNIZATION_TRACK.md`, `docs/MANUAL_QA_FIXTURES.md` | Repo docs explain current verified baseline, active horizon, deterministic manual QA path and parallel modernization lab without chat-history dependency. | `doc_only`, `tested` | Distinguishes current operational confidence from future Hebrew NLP confidence and keeps modernization outside mainline runtime scope. |
| PATCH-057 | EP-002 | Cross-role continuity hardening before institutional breadth | hardening | `verified` | `unassigned` | PATCH-047, PATCH-052 | `app/services/package_lifecycle_service.py`, workspace services/templates, `tests/integration/` | Teacher → reviewer → publish → student → progress/SRS handoffs use one continuity model instead of shell-local interpretations. | `code_present`, `tested`, `runtime_verified` | Closed as the final service splice before EP-006; shells now share one continuity summary and role-handoff model. |
| PATCH-058 | EP-013 | Richer shell depth across current role-based surfaces | core | `verified` | `unassigned` | PATCH-057 | current shell templates/partials, workspace DTOs/services | Existing student/teacher/reviewer shells gain deeper operational panels and clearer role-appropriate context without shell sprawl. | `code_present`, `tested`, `runtime_verified` | Delivered via deeper side panels and shared partials instead of adding more surfaces. |
| PATCH-059 | EP-013 | Premium trust depth over operational provenance and confidence | hardening | `verified` | `unassigned` | PATCH-057, PATCH-058 | workspace DTOs/services/templates, runtime trust payloads, `tests/integration/` | Provenance/confidence becomes more actionable and traceable while staying operational, not faux-NLP confidence. | `code_present`, `tested`, `runtime_verified` | Trust markers now carry blockers, low-trust reasons and references without crossing into future NLP confidence scope. |
| PATCH-060 | EP-003 | Behavioural regression completion for cross-role drift | tests | `verified` | `unassigned` | PATCH-057, PATCH-058, PATCH-059 | `tests/integration/test_workspace_*.py`, `tests/integration/test_api_smoke.py` | Cross-role drift, stale trust states, blocked/missing distinctions and continuity regressions are caught automatically. | `tested`, `runtime_verified` | Added dedicated continuity regression coverage and expanded operational/provenance assertions. |
| PATCH-061 | EP-012 | Merge-gate institutionalization and CI-backed quality rule | hardening | `verified` | `unassigned` | PATCH-053, PATCH-055, PATCH-060 | `.github/workflows/*`, `scripts/quality_gate.ps1`, docs | Quality gate, migration smoke, runtime startup smoke and manual QA seed become project rule, not local operator memory. | `code_present`, `tested`, `runtime_verified` | GitHub Actions now executes the canonical PowerShell gate on push/PR. |
| PATCH-062 | EP-006 | Cohort/admin service and API baseline | core | `verified` | `unassigned` | PATCH-057, PATCH-061 | `app/services/course_service.py`, `app/services/cohort_service.py`, `app/services/admin_ops_service.py`, `api/v1/courses.py`, `api/v1/cohorts.py`, `api/v1/admin.py`, `tests/integration/test_course_cohort_api.py`, `tests/integration/test_admin_ops_api.py` | Institutional flows are operational: course operational context, cohorts, membership, publish targets and admin-safe scope/library views are runtime-backed and tested. | `code_present`, `tested`, `runtime_verified` | Reused existing repositories/UoW without premature schema churn. |
| PATCH-063 | EP-006 | Course/admin/library workspace production slice | core | `verified` | `unassigned` | PATCH-062 | `app/presentation/course_admin_workspace.py`, `app/services/course_admin_workspace_service.py`, `app/templates/course_*.html`, `app/templates/admin_*.html`, `tests/integration/test_course_admin_workspace.py` | Course/admin/library surfaces are real working server-rendered slices with object-centric routing, actionable states and role-safe boundaries. | `code_present`, `tested`, `runtime_verified` | Institutional surfaces extend current workspace system without shell sprawl. |
| PATCH-064 | EP-006 | Assignment/cohort operational analytics and continuity | hardening | `verified` | `unassigned` | PATCH-062, PATCH-063 | `app/services/course_service.py`, `app/services/course_admin_workspace_service.py`, `tests/integration/test_course_assignment_analytics.py` | Course/cohort surfaces show assignment reach, learner uptake and actionable continuity instead of CRUD-only metadata. | `code_present`, `tested`, `runtime_verified` | Institutional breadth now carries operational summary, not just object lists. |
| PATCH-065 | EP-006 | EP-006 regression fixtures and docs sync | tests | `verified` | `unassigned` | PATCH-062, PATCH-063, PATCH-064 | `scripts/seed_course_admin_manual_qa.py`, `scripts/seed_course_admin_manual_qa.ps1`, `docs/MANUAL_QA_FIXTURES.md`, source-of-truth docs | One deterministic command seeds institutional surfaces, and docs/manual QA baseline reflect the new course/admin execution slice. | `code_present`, `tested`, `runtime_verified` | Course/admin fixtures are now part of ongoing acceptance and merge ritual. |
| PATCH-066 | EP-010 | Retrieval domain contracts and persistence baseline | core | `verified` | `unassigned` | PATCH-062, PATCH-061 | `app/dto/search.py`, `app/services/search_service.py`, `infra/db/repositories/search_repository.py`, `infra/db/models/search_index_job.py`, `infra/db/models/retrieval_trace.py`, DI wiring | Search becomes explicit service boundary with persisted retrieval traces and index-job baseline over existing schema. | `code_present`, `tested`, `runtime_verified` | Trace fields are carried via current JSON ledger; no false claim of vector runtime activation. |
| PATCH-067 | EP-010 | Deterministic lexical retrieval baseline with future vector slot | core | `verified` | `unassigned` | PATCH-066 | `app/services/search_service.py`, `scripts/seed_search_manual_qa.py`, `scripts/seed_search_manual_qa.ps1`, `tests/integration/test_search_service.py`, `tests/integration/test_search_nonhappy_paths.py` | Current mainline has usable deterministic retrieval with stable ranking, role-safe visibility and repeatable index rebuild path. | `code_present`, `tested`, `runtime_verified` | Explicitly lexical/object-centric now, with future vector/rerank slot left separate. |
| PATCH-068 | EP-010 | Shared search API context panel and deep links | core | `verified` | `unassigned` | PATCH-066, PATCH-067 | `api/v1/search.py`, `app/presentation/shared_search.py`, `app/templates/shared_search_results.html`, `app/templates/partials/context_panel.html`, `tests/integration/test_search_api.py`, `tests/integration/test_search_workspace_routing.py` | Shared search surface is role-safe, object-centric and deep-link aware across course/package/cohort/review contexts. | `code_present`, `tested`, `runtime_verified` | Student view stays lean; admin/reviewer complexity is not leaked. |
| PATCH-069 | EP-010 | Retrieval trace visibility and explainability | hardening | `verified` | `unassigned` | PATCH-066, PATCH-068 | `app/services/search_service.py`, `api/v1/search.py`, `tests/integration/test_retrieval_trace_visibility.py` | Search responses expose trace id and short ranking explanation so retrieval is diagnosable without faux ML confidence. | `code_present`, `tested`, `runtime_verified` | Explainability stays short, operational and evidence-friendly. |
| PATCH-070 | EP-010 | EP-010 behavioural closure fixtures and docs sync | tests | `verified` | `unassigned` | PATCH-067, PATCH-068, PATCH-069 | search tests, manual QA seed scripts, source-of-truth docs | Retrieval/search hardening has deterministic test evidence, manual QA path and docs sync. | `tested`, `runtime_verified` | Closed as the current lexical/evidence slice, not full future retrieval maturity. |
| PATCH-071 | EP-009 | Evaluation run ledger and service baseline | core | `verified` | `unassigned` | PATCH-066, PATCH-061 | `app/dto/evaluation.py`, `app/services/evaluation_service.py`, `infra/db/repositories/evaluation_repository.py`, `api/v1/evaluation.py`, `infra/db/models/evaluation_run.py`, tests | Evaluation becomes explicit operational layer: runs are queryable, reproducible and artifact-backed even before Hebrew runtime adapters activate. | `code_present`, `tested`, `runtime_verified` | Current ledger uses existing schema plus structured `summary_json`, which is sufficient for prep slice. |
| PATCH-072 | EP-009 | Hebrew-first goldens registry and manifests | tests | `verified` | `unassigned` | PATCH-071 | `eval/goldens/*`, `eval/manifests/*` | Goldens/manifests exist for current mainline retrieval/workspace/review suites, while future Hebrew runtime metrics remain clearly stubbed. | `code_present`, `tested` | Keeps future runtime quality categories documented but inactive. |
| PATCH-073 | EP-009 | Current-mainline metrics harness with future adapter slots | hardening | `verified` | `unassigned` | PATCH-071, PATCH-072 | `eval/metrics/*`, `scripts/run_eval_suite.py`, `tests/integration/test_evaluation_service.py`, `tests/integration/test_evaluation_smoke.py` | Measurable metrics now exist for retrieval, workspace honesty and review/publish integrity; future Hebrew runtime slots remain explicit stubs. | `code_present`, `tested`, `runtime_verified` | Prep slice is measurable without overstating runtime NLP coverage. |
| PATCH-074 | EP-009 | Evaluation smoke integration into local and CI gates | hardening | `verified` | `unassigned` | PATCH-073, PATCH-061 | `scripts/evaluation_smoke.ps1`, `scripts/quality_gate.ps1`, `.github/workflows/quality-gate.yml` | One PowerShell path runs evaluation smoke locally and in CI, with report artifacts persisted under `artifacts/eval/`. | `code_present`, `tested`, `runtime_verified` | Evaluation smoke is now part of canonical merge ritual. |
| PATCH-075 | EP-009 | EP-009 prep docs and status semantics | docs | `verified` | `unassigned` | PATCH-071, PATCH-072, PATCH-073, PATCH-074 | `docs/EVALUATION_HARNESS.md`, source-of-truth docs | Docs explicitly distinguish current measurable prep slice from future Hebrew runtime evaluation scope. | `doc_only`, `tested` | Prevents accidental scope inflation and keeps status semantics honest. |
| PATCH-076 | EP-013 | UI/UX blueprint foundation and module families | docs | `verified` | `unassigned` | PATCH-034, PATCH-035, PATCH-056 | `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`, `docs/UI_UX_EXECUTION_PLAN.md` | Blueprint exists as canonical handoff layer with module families, maturity vocabulary, role/workspace matrix and pilot boundary. | `doc_only`, `tested` | Establishes implementation-facing layer without overstating runtime implementation. |
| PATCH-077 | EP-013 | Role, screen and state blueprint | docs | `verified` | `unassigned` | PATCH-076 | `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md` | Every role has explicit screens, states, authority rules and prohibited controls. | `doc_only`, `tested` | Prevents one-screen-for-all drift and keeps authority logic visible before implementation. |
| PATCH-078 | EP-013 | Priority and epic dependency mapping for UI modules | docs | `verified` | `unassigned` | PATCH-076, PATCH-077 | `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`, `docs/ROADMAP.md`, `docs/EPIC_PATCH_REGISTER.md` | P0/P1/P2 and pilot/next/later/lab buckets are tied to explicit module families and epic dependencies. | `doc_only`, `tested` | Includes EP-005, EP-007, EP-008, EP-009, EP-010 and EP-011 without pretending equal maturity. |
| PATCH-079 | EP-013 | Integration roadmap hooks for UI blueprint | docs | `verified` | `unassigned` | PATCH-076, PATCH-078 | `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md` | Integration families are mapped to modules/screens with cost class and source-of-truth rules. | `doc_only`, `tested` | Free-first and extension-vs-canonical rules are now operationalized for implementation planning. |
| PATCH-080 | EP-013 | Blueprint discoverability and execution-plane alignment | docs | `verified` | `unassigned` | PATCH-076, PATCH-077, PATCH-078, PATCH-079 | `README.md`, `docs/UI_UX_EXECUTION_PLAN.md`, `docs/ROADMAP.md`, `docs/EPIC_PATCH_REGISTER.md` | Repo clearly explains relationship between research docs, execution docs and blueprint handoff layer. | `doc_only`, `tested` | Makes blueprint discoverable without chat history and keeps runtime-truth boundary intact. |
| PATCH-081 | EP-007 | Stack registry and capability model for future runtime families | foundation | `verified` | `unassigned` | PATCH-080, PATCH-075 | `docs/NLP_PIPELINE_SPEECH_STACK_PREP.md`, `app/config.py`, `app/contracts/runtime_capabilities.py`, `.env.example` | Hebrew NLP, document pipeline, speech, retrieval and integration families have canonical capability states and remain `prep_only` by default. | `code_present`, `tested`, `runtime_verified` | Establishes code-level prep registry without activating new runtime perimeter. |
| PATCH-082 | EP-007 | Adapter contracts and prep-only skeleton modules | foundation | `verified` | `unassigned` | PATCH-081 | `app/contracts/*`, `app/adapters/*` | Future stacks have stable contracts and importable adapter skeletons without model loading, network calls or startup hooks. | `code_present`, `tested`, `runtime_verified` | Keeps future UI/service work vendor-decoupled while preserving current mainline stability. |
| PATCH-083 | EP-007 | Optional dependency groups and environment framing | hardening | `verified` | `unassigned` | PATCH-081, PATCH-082 | `requirements/*.txt`, `.env.example`, `app/.env.example`, `docs/SETUP_GUIDE.md` | Future runtime families install through explicit optional groups and env flags, not through base runtime dependency sprawl. | `code_present`, `tested` | Makes prep-layer reproducible without polluting current baseline install path. |
| PATCH-084 | EP-009 | Stack prep smoke and registry verification path | tests | `verified` | `unassigned` | PATCH-082, PATCH-083 | `scripts/stack_prep_smoke.ps1`, `scripts/stack_prep_smoke.py`, `tests/integration/test_stack_prep_registry.py` | One repeatable command verifies prep-only contracts, adapter imports and capability states while confirming no family is accidentally runtime-active. | `tested`, `runtime_verified` | Prep smoke is intentionally separate from current canonical merge gate until optional groups are needed in active delivery. |
| PATCH-085 | EP-007 | Prep-layer docs sync across architecture, blueprint and modernization track | docs | `verified` | `unassigned` | PATCH-081, PATCH-082, PATCH-083, PATCH-084 | `README.md`, `docs/ARCHITECTURE.md`, `docs/AI_NLP_MODERNIZATION_TRACK.md`, `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`, `docs/GAP_ANALYSIS.md`, `docs/SETUP_GUIDE.md`, `docs/EPIC_PATCH_REGISTER.md` | Repo explains the prep-only stack layer, its boundaries and how it supports future UI/runtime work without overstating current implementation. | `doc_only`, `tested` | Keeps current trustworthy-shell boundary intact while making future adapter families concrete. |
| PATCH-086 | EP-013 | Pilot product requirements and frontend implementation foundation | docs | `verified` | `unassigned` | PATCH-080, PATCH-085 | `docs/PILOT_PRODUCT_REQUIREMENTS.md`, `docs/FRONTEND_IMPLEMENTATION_ARCHITECTURE.md`, `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`, `docs/EPIC_PATCH_REGISTER.md`, `README.md` | Pilot scope is fixed as a working product boundary, and frontend execution model is locked as SSR-first progressive enhancement over current FastAPI/Jinja runtime. | `doc_only`, `tested` | Creates the first buildable implementation-layer below blueprint and above screen/component specs. |
| PATCH-087 | EP-013 | Pilot screen specs and role-task flows | docs | `verified` | `unassigned` | PATCH-086 | `docs/UI_SCREEN_SPECS_PILOT.md`, `docs/UX_FLOWS_LEARNER.md`, `docs/UX_FLOWS_TEACHER.md`, `docs/UX_FLOWS_REVIEWER_ADMIN.md`, `docs/UI_GOVERNANCE_STANDARD_PREMIUM_PLATFORM.md`, `docs/UI_UX_EXECUTION_PLAN.md`, `docs/EPIC_PATCH_REGISTER.md` | Every pilot-critical surface is now screen-defined and every critical role has explicit task flows instead of relying on blueprint-only abstraction. | `doc_only`, `tested` | Turns pilot from module-level planning into buildable screen-and-flow form. |
| PATCH-088 | EP-013 | Components states tokens and pilot acceptance layer | docs | `verified` | `unassigned` | PATCH-086, PATCH-087 | `docs/UI_COMPONENT_SPEC.md`, `docs/UI_STATE_CONTRACTS.md`, `docs/DESIGN_TOKENS_STANDARD.md`, `docs/UI_ACCEPTANCE_CRITERIA_PILOT.md`, `docs/UI_GOVERNANCE_STANDARD_PREMIUM_PLATFORM.md`, `docs/FRONTEND_IMPLEMENTATION_ARCHITECTURE.md`, `docs/EPIC_PATCH_REGISTER.md`, `README.md` | Pilot UI build now has explicit reusable component inventory, state contracts, token baseline and QA acceptance basis. | `doc_only`, `tested` | Completes the minimal implementation-layer needed before high-volume pilot UI coding. |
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
| Manual QA seed green | Deterministic seed entities и маршруты доступны для ручной проверки. | EP-012, EP-013 trust-sensitive patches. |
| Trace/evidence visible | Workspace flows имеют traceable runtime evidence for diagnosis. | EP-012 hardening patches. |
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
   - обновить `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`, если меняются modules, screens, priorities или dependency mapping;
   - обновить `docs/NLP_PIPELINE_SPEECH_STACK_PREP.md`, если меняются adapter families, capability states или optional dependency groups;
   - проверить `docs/ARCHITECTURE.md`;
   - проверить `docs/GAP_ANALYSIS.md`;
   - обновить README/document map при изменении baseline.

## Current Snapshot (post-PROMPT 8)
- **Runnable now**
  Alembic baseline, FastAPI shell, DI/bootstrap, `app/main.py`, health/readiness endpoints, content/review/assignment/course surfaces, student/teacher/reviewer/course-admin server-rendered workspaces, shared search surface, API smoke, quality gate, deterministic manual QA seed paths and current-mainline evaluation smoke.
- **Verified now**
  Async repositories/UoW integration tests, API smoke tests, runtime import, runtime startup, schema-aware health/readiness, auth mismatch tests, course lifecycle/governance behavioural tests, learning progress/events behavioural tests, event-driven analytics behavioural tests, reading/package/glossary behavioural matrix, review/publish invariants, audit trail coverage, query/index tuning groundwork, Student Reading Workspace slice (`PATCH-044`), SRS queue baseline (`PATCH-032`), Teacher Authoring Workspace shell (`PATCH-045`), Reviewer/Governance Workspace shell (`PATCH-046`), Cross-role lifecycle visibility hardening (`PATCH-047`), surface-state runtime hardening (`PATCH-048`), deeper operational side panels (`PATCH-049`), operational provenance/confidence slice (`PATCH-050`), behavioural regression expansion (`PATCH-051`), service continuity hardening (`PATCH-052`), merge ritual quality gate (`PATCH-053`), observability/evidence groundwork (`PATCH-054`), deterministic manual QA fixtures (`PATCH-055`), full docs sync (`PATCH-056`), cross-role continuity hardening (`PATCH-057`), richer shell depth (`PATCH-058`), premium trust depth (`PATCH-059`), regression completion (`PATCH-060`), CI-backed merge discipline (`PATCH-061`), institutional course/cohort/admin baseline (`PATCH-062` to `PATCH-065`), retrieval/search baseline (`PATCH-066` to `PATCH-070`), evaluation prep slice (`PATCH-071` to `PATCH-075`), UI/UX blueprint docs-series (`PATCH-076` to `PATCH-080`), stack-prep registry and adapter skeleton layer (`PATCH-081` to `PATCH-085`), lint and format checks.
- **Incomplete now**
  Service completeness beyond current baseline, analytics completeness, deeper institutional breadth, deeper retrieval/search maturity, full evaluation harness, real NLP/document pipeline/speech/provider router runtime.
- **UI/UX state now**
  Workspace strategy и Hebrew-first interaction logic уже governing; student, teacher и reviewer production slices stitched общей lifecycle visibility, richer shell depth and stronger operational trust/provenance slice. Дополнительно зафиксирован implementation-facing blueprint layer (`PATCH-076`..`PATCH-080`) и минимальный buildable implementation-layer for pilot delivery (`PATCH-086`..`PATCH-088`): pilot scope, frontend model, screen specs, role flows, component/state/token rules и shared acceptance basis.
- **Future runtime prep state now**
  Hebrew NLP, document pipeline, speech, semantic retrieval and integration families now have prep-only contracts, adapter skeletons, capability flags, optional dependency groups and smoke path, but none of them are active in current mainline runtime.
- **Immediate focus**
  Tactical horizon now sits inside `EP-006`, `EP-010` and `EP-009-prep`, while `EP-013` now owns a fixed blueprint baseline for pilot and next-stage UI implementation without claiming active Hebrew NLP/document/speech runtime.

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
- `.\scripts\quality_gate.ps1` green для app-impacting patches;
- `pytest` green по релевантному scope;
- `ruff check .` green;
- `ruff format --check .` green;
- runtime import/app startup green для app-impacting patches;
- smoke/API behavioural verification для HTTP-facing patches;
- `.\scripts\migration_smoke.ps1` green для migration-impacting patches;
- `.\scripts\seed_workspace_manual_qa.ps1` green для trust-sensitive shell patches и ручной приёмки;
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
