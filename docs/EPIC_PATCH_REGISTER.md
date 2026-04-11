# Epic & Patch Register — Hebrew-first EdTech Platform

## Purpose
`docs/EPIC_PATCH_REGISTER.md` фиксирует исполнение: какие эпики реально ведутся, какими patch-сериями они закрываются, что блокирует следующий шаг, и какое evidence требуется для перевода работы в `verified`.

Этот документ не заменяет:
- `docs/ROADMAP.md` как стратегическую разбивку по итерациям;
- `docs/GAP_ANALYSIS.md` как источник правды о текущем состоянии и пробелах;
- `docs/ARCHITECTURE.md` и ADR как архитектурные границы и законы.

Ежедневное использование:
- при открытии нового направления сначала определить `Epic ID`;
- затем открыть или обновить operational patches;
- при изменении baseline синхронизировать статус, evidence и связанные source-of-truth документы;
- использовать этот файл как рабочий реестр исполнения, а не как narrative-отчёт.

## Canonical Usage Rules
- `docs/ROADMAP.md` отвечает за стратегические итерации и горизонт поставки.
- `docs/GAP_ANALYSIS.md` отвечает за текущее состояние, пробелы и priority matrix.
- `docs/ARCHITECTURE.md` и ADR отвечают за границы, anti-responsibilities и архитектурные законы.
- `docs/EPIC_PATCH_REGISTER.md` отвечает за исполнение: active epics, patch-серии, зависимости, status transitions и evidence.
- Обновление этого документа обязательно при открытии эпика, запуске patch-серии, переводе patch в `implemented`, переводе patch в `verified` и закрытии эпика.
- Если patch меняет baseline проекта, вместе с этим документом должны быть синхронизированы `README.md`, `docs/GAP_ANALYSIS.md` и `docs/ARCHITECTURE.md`.

## Status Vocabulary

### Epic Status
| Status | Meaning |
|---|---|
| `planned` | Эпик признан необходимым, но execution ещё не стартовал. |
| `active` | Эпик находится в текущем execution horizon. |
| `blocked` | Эпик не может двигаться без закрытия зависимости или снятия риска. |
| `done` | Код и документы собраны, но verification ещё не завершён полностью. |
| `verified` | Эпик закрыт кодом, тестами, runtime-проверкой и синхронизированной документацией. |

### Patch Status
| Status | Meaning |
|---|---|
| `planned` | Patch определён, но работа ещё не началась. |
| `in_progress` | Patch сейчас исполняется. |
| `blocked` | Patch упёрся в dependency, runtime issue или архитектурное ограничение. |
| `implemented` | Изменения внесены, но verification или evidence ещё не завершены. |
| `verified` | Patch подтверждён требуемыми проверками и evidence. |
| `deferred` | Patch сознательно отложен в пользу более приоритетного execution horizon. |

### Confidence / Evidence Status
| Status | Meaning |
|---|---|
| `doc_only` | Тема описана, но не подтверждена кодом. |
| `code_present` | Код и структуры присутствуют, но тестов или runtime-доказательства недостаточно. |
| `tested` | Есть код и релевантные тесты. |
| `runtime_verified` | Есть код, тесты и подтверждённое поведение на runtime boundary. |

## Priority Vocabulary
| Priority | Meaning |
|---|---|
| `P0` | Критично для ближайшего product spine и execution continuity. |
| `P1` | Следующий важный слой после P0. |
| `P2` | Значимо, но не должно обгонять текущий foundation. |
| `P3` | Дальний горизонт или optional expansion. |

### Execution Urgency
| Urgency | Meaning |
|---|---|
| `urgent` | Непосредственно влияет на ближайший execution horizon. |
| `important` | Нужно в обозримом цикле, но не раньше активных urgent workstreams. |
| `later` | Осознанно отложено. |

## Strategic Epics Register
| Epic ID | Epic Name | Horizon | Priority | Current Status | Current Iteration Alignment | Depends On | Governing Docs | ADR Links | Short Goal | Exit Criteria | Current Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EP-001 | App/Application Shell Completion | strategic | P0 | `done` | Iteration 1 | ORM/repositories/UoW baseline | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `docs/ARCHITECTURE.md`, `README.md` | ADR-001, ADR-003, ADR-005 | Довести shell приложения до устойчивого runnable baseline. | App стартует, DI wiring работает, API shell и health/readiness проходят, docs синхронизированы. | После PROMPT 8 shell уже runnable; remaining risk переместился в hardening. |
| EP-002 | Service Layer Completion | strategic | P0 | `active` | Iteration 1–2 | EP-001 | `docs/GAP_ANALYSIS.md`, `docs/ARCHITECTURE.md`, `context_synthesis.md` | ADR-003, ADR-004, ADR-005 | Закрыть неполные application/services flows поверх собранной HTTP boundary. | `course`, `learning_state`, `analytics` и соседние workflows больше не являются stub/partial, поведение закреплено тестами. | Это главный execution focus после PROMPT 8. |
| EP-003 | API Truth & Behavioural Testing | strategic | P0 | `active` | Iteration 1–2 | EP-001 | `docs/GAP_ANALYSIS.md`, `docs/ROADMAP.md`, `README.md` | ADR-003, ADR-004 | Расширить confidence от smoke до поведенческой уверенности на HTTP boundary. | Happy path, failure path, auth/dependency wiring, publish/review invariants и transaction behaviour подтверждены API-level tests. | Smoke уже есть, но coverage пока минимальный. |
| EP-004 | Review / Governance Hardening | strategic | P0 | `active` | Iteration 1–2 | EP-001, EP-002, EP-003 | `docs/ARCHITECTURE.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-004, ADR-003 | Усилить mandatory review gates, version snapshots и audit discipline. | Publish невозможен в обход review/version/audit, правила покрыты behavioural tests. | Уже есть baseline, но нужен policy-grade hardening. |
| EP-005 | Learning State / SRS | strategic | P1 | `planned` | Iteration 2 | EP-002, EP-003 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-003, ADR-005 | Сделать repeatable learning loop: events, state, next actions, SRS queue. | `learning_state`, `learning_event`, `srs_card` работают как application loop, а не как schema presence. | Рано активировать до закрытия service completeness foundation. |
| EP-006 | Course / Cohort / Admin Operations | strategic | P1 | `planned` | Iteration 3 | EP-002, EP-003 | `docs/ROADMAP.md`, `docs/ARCHITECTURE.md`, `context_synthesis.md` | ADR-005, ADR-003 | Довести course/cohort/admin surfaces до operational readiness. | Course/cohort/admin APIs покрывают рабочие сценарии, а не только shell operations. | Не должен обгонять P0 hardening. |
| EP-007 | Hebrew NLP Core Runtime | strategic | P1 | `planned` | Iteration 4 | EP-002, EP-003, EP-004 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `context_synthesis.md` | ADR-001, ADR-002 | Реализовать отдельный Hebrew NLP runtime слой за чёткой boundary. | Runtime adapters для morphology/lemma/nikud/ambiguity существуют, проходят quality gates и не ломают review spine. | Осознанно не активен сейчас. |
| EP-008 | Document Pipeline Runtime | strategic | P1 | `planned` | Iteration 4 | EP-002, EP-003, EP-004 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-003 | Реализовать ingest/OCR/layout/segmentation runtime. | Документ превращается в package через runtime pipeline с evidence и quality gates. | Нельзя активировать раньше trustworthy shell. |
| EP-009 | Evaluation / Quality Gates Harness | strategic | P1 | `planned` | Iteration 4 | EP-003, EP-004, EP-007, EP-008 | `docs/ROADMAP.md`, `docs/HEBREW_FIRST_TECHNICAL_NOTES.md`, `context_synthesis.md` | ADR-001, ADR-002, ADR-004 | Ввести measurable Hebrew-first quality gates. | Golden sets, regression gates и quality evidence встроены в release discipline. | Пока нет active runtime adapters, эпик остаётся planned. |
| EP-010 | Search / Retrieval Hardening | strategic | P2 | `planned` | Iteration 3–4 | EP-002, EP-003 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-003 | Усилить indexing, traces, query correctness и retrieval trust. | Search/retrieval перестают быть schema-only и получают repeatable behavioural coverage. | Нужен после укрепления service/API baseline. |
| EP-011 | Speech / Provider Router / Enterprise Expansion | strategic | P3 | `planned` | Iteration 5 | EP-002, EP-003, EP-007, EP-008, EP-009 | `docs/ROADMAP.md`, `docs/GAP_ANALYSIS.md`, `context_synthesis.md` | ADR-001, ADR-002 | Добавить speech, provider routing и enterprise operational envelope. | Speech/provider runtime существует без обхода observability, quota и architecture boundaries. | Явно не active до закрытия foundation и Hebrew runtime. |
| EP-012 | Operational Hardening (bootstrap, migrations, CI discipline) | strategic | P0 | `active` | Iteration 1–2 | EP-001, EP-003 | `docs/GAP_ANALYSIS.md`, `README.md`, `docs/SETUP_GUIDE.md` | ADR-001 | Сделать startup/bootstrap/migrations discipline repeatable и управляемой. | Bootstrap не конфликтует с Alembic, migration flow repeatable, merge gate устойчив и воспроизводим. | Сейчас это один из главных active epics из-за реального конфликта `create_all` vs Alembic. |

## Current Active Epics
- `EP-002` Service Layer Completion
  Причина: после PROMPT 8 именно неполный service layer стал главным execution risk.
- `EP-003` API Truth & Behavioural Testing
  Причина: smoke уже есть, но нужен следующий слой доверия на HTTP boundary.
- `EP-004` Review / Governance Hardening
  Причина: mandatory review/version/audit должны быть закреплены не только кодом, но и behavioural evidence.
- `EP-012` Operational Hardening
  Причина: bootstrap/migration discipline ещё может конфликтовать в dev runtime и должен быть стабилизирован до следующего роста системы.

## Next Up
- `EP-005` Learning State / SRS
  После закрытия текущего P0 hardening это будет следующий repeatable loop.
- `EP-006` Course / Cohort / Admin Operations
  После service/API hardening можно расширять operational surfaces.
- `EP-010` Search / Retrieval Hardening
  После укрепления shell и сервисов можно переходить к correctness/perf-trust для retrieval.

## Blocked / At Risk
- `EP-007` Hebrew NLP Core Runtime
  Заблокирован правилом dependency order: нельзя начинать runtime NLP раньше trustworthy publish/review/application spine.
- `EP-008` Document Pipeline Runtime
  Заблокирован по той же причине и по отсутствию quality harness.
- `EP-011` Speech / Provider Router / Enterprise Expansion
  Заблокирован до service/API hardening и до появления зрелого evidence model для heavier runtime layers.
- `EP-012` Operational Hardening
  Текущий риск: конфликт between `create_all` bootstrap и Alembic-managed schema на dev SQLite.

## Operational Patch Register
| Patch ID | Epic ID | Patch Title | Scope Type | Status | Owner | Depends On | Files / Surfaces | Acceptance / DoD | Evidence Expected | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| PATCH-021 | EP-012 | Reconcile dev bootstrap with Alembic ownership | foundation | `planned` | `unassigned` | EP-001 | `app/app_factory.py`, `infra/db/session.py`, `alembic/env.py`, `docs/SETUP_GUIDE.md`, `README.md` | Dev startup не создаёт schema в обход Alembic; documented local bootstrap path единственный и repeatable. | `tested`, `runtime_verified` | Закрывает уже наблюдавшийся конфликт `table already exists`. |
| PATCH-022 | EP-012 | Migration discipline and local database reset rules | docs | `planned` | `unassigned` | PATCH-021 | `docs/SETUP_GUIDE.md`, `README.md`, `docs/EPIC_PATCH_REGISTER.md` | У проекта есть однозначный local workflow: fresh DB, stamp, reset, upgrade. | `doc_only`, `tested` | Документация должна исключать ambiguous bootstrap paths. |
| PATCH-023 | EP-003 | Expand health/readiness/startup behavioural tests | tests | `planned` | `unassigned` | EP-001 | `tests/integration/test_api_smoke.py`, `api/v1/health.py`, `app/app_factory.py` | Проверяются startup/shutdown, readiness semantics, wiring failures и migration-aware startup behaviour. | `tested`, `runtime_verified` | Следующий шаг после текущего smoke baseline. |
| PATCH-024 | EP-003 | API auth/dependency behavioural coverage | tests | `planned` | `unassigned` | EP-001 | `api/v1/dependencies.py`, `api/v1/*`, `tests/integration/` | Header-based auth skeleton имеет позитивные и негативные behavioural tests на mismatch/required actor. | `tested` | Нужен до расширения app surface. |
| PATCH-025 | EP-002 | Course service completion beyond shell CRUD | core | `planned` | `unassigned` | EP-001, EP-003 | `app/services/course_service.py`, `api/v1/courses.py`, `tests/integration/` | Course flows поддерживают operational invariants, а не только create/list/detail. | `tested`, `runtime_verified` | Привязан к gap о service completeness. |
| PATCH-026 | EP-002 | Learning state service implementation and orchestration | core | `planned` | `unassigned` | EP-001, EP-003 | `app/services/learning_state_service.py`, `api/v1/readings.py`, `tests/integration/` | `learning_state` перестаёт быть schema-only и получает real application behaviour. | `tested`, `runtime_verified` | Первый мост к EP-005. |
| PATCH-027 | EP-002 | Analytics service baseline without scope creep | core | `planned` | `unassigned` | EP-001, EP-003 | `app/services/analytics_service.py`, `tests/unit/`, `tests/integration/` | Analytics получает minimal operational baseline без premature dashboards/BI expansion. | `tested` | Делать только как application baseline, не как product analytics platform. |
| PATCH-028 | EP-004 | Review decision, snapshot and publish invariants tests | tests | `planned` | `unassigned` | EP-003 | `app/services/review_service.py`, `app/services/assignment_service.py`, `infra/db/repositories/review_repository.py`, `tests/integration/` | Review/assign/publish path покрыт happy/failure cases и не допускает bypass of review/version rules. | `tested`, `runtime_verified` | Нужен для trustworthy shell. |
| PATCH-029 | EP-004 | Audit event coverage for governance-critical paths | hardening | `planned` | `unassigned` | PATCH-028 | `app/services/review_service.py`, `app/services/assignment_service.py`, `infra/db/repositories/review_repository.py`, `tests/integration/` | Governance-critical transitions оставляют проверяемый audit trail. | `tested` | Усиливает review spine перед NLP expansion. |
| PATCH-030 | EP-003 | Reading/package/glossary API behavioural matrix | tests | `planned` | `unassigned` | EP-001 | `api/v1/readings.py`, `api/v1/packages.py`, `api/v1/glossary.py`, `tests/integration/` | Endpoint matrix покрывает success/failure/not-found/forbidden and payload boundary behaviour. | `tested`, `runtime_verified` | Прямой ответ на “API truth beyond smoke”. |
| PATCH-031 | EP-012 | Query/index tuning groundwork for inbox and list views | perf | `planned` | `unassigned` | EP-003 | `infra/db/repositories/*`, `alembic/versions/*`, `tests/integration/` | Определены query hotspots, добавлены нужные indexes, не сломана correctness baseline. | `tested` | Не стартовать раньше behavioural confidence на тех же поверхностях. |
| PATCH-032 | EP-005 | SRS queue and next-action baseline | core | `deferred` | `unassigned` | PATCH-026 | `app/services/learning_state_service.py`, `infra/db/repositories/learning_repository.py`, `tests/integration/` | SRS и next actions появляются как repeatable loop. | `tested`, `runtime_verified` | Отложен до закрытия current P0 operational horizon. |
| PATCH-033 | EP-006 | Cohort/admin operational APIs | core | `deferred` | `unassigned` | PATCH-025, PATCH-024 | `api/v1/courses.py`, new admin surfaces, `tests/integration/` | Course/cohort/admin operations выходят за рамки shell CRUD. | `tested`, `runtime_verified` | Не активировать, пока service completeness ещё не закрыт. |

## Evidence Model
| Evidence Type | Meaning | Required For |
|---|---|---|
| Code diff present | Изменения реально присутствуют в репозитории. | Любой patch минимум уровня `implemented`. |
| Tests added/updated | Есть новые или скорректированные tests под поведение patch. | `tests`, `core`, `hardening`, `perf`. |
| Pytest green | Релевантный pytest suite проходит. | Patch `verified`, Epic `done`/`verified`. |
| Runtime import green | Критический import chain проходит. | App/bootstrap patches. |
| App startup green | Приложение стартует без runtime failure. | EP-001, EP-003, EP-012. |
| Smoke/API behaviour verified | HTTP boundary подтверждён реальными запросами и behavioural checks. | EP-003, EP-004, EP-005, EP-006. |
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
   - привязать patch к конкретному `Epic ID`.
3. Когда patch закончен кодом, но ещё не верифицирован:
   - перевести статус в `implemented`;
   - заполнить evidence фактом наличия кода и ожидаемыми проверками.
4. Когда patch прошёл релевантные проверки:
   - перевести статус в `verified`;
   - добавить evidence в commit/PR notes и синхронизировать source-of-truth docs при необходимости.
5. Epic переводится в `done`, когда все обязательные patches реализованы, но общая verification рамка ещё не завершена.
6. Epic переводится в `verified`, когда exit criteria закрыты кодом, тестами, runtime evidence и документацией.
7. При каждом изменении baseline:
   - обновить `README.md`;
   - обновить `docs/GAP_ANALYSIS.md`;
   - обновить `docs/ARCHITECTURE.md`;
   - обновить ADR, если изменилась service boundary или architectural law.

## Current Snapshot (post-PROMPT 8)
- **Runnable now**
  Alembic baseline, FastAPI shell, DI/bootstrap, `app/main.py`, health/readiness endpoints, базовые content/review/assignment/course surfaces, API smoke.
- **Verified now**
  Async repositories/UoW integration tests, API smoke tests, runtime import, app startup, health/readiness, lint and format checks.
- **Incomplete now**
  Service completeness beyond shell baseline, behavioural API coverage beyond smoke, bootstrap/migration hardening, learning/SRS application loop, analytics completeness, real NLP/document pipeline/speech/provider router runtime.
- **Immediate focus**
  `EP-002`, `EP-003`, `EP-004`, `EP-012`.

Этот snapshot должен оставаться согласованным с `README.md`, `docs/GAP_ANALYSIS.md` и `docs/ARCHITECTURE.md`.

## Dependency Rules
- Нельзя стартовать Hebrew NLP runtime (`EP-007`) до стабилизации publish/review/application spine (`EP-002`, `EP-003`, `EP-004`, `EP-012`).
- Нельзя расширять speech/provider router (`EP-011`) раньше service/API hardening и без evidence-driven operational baseline.
- Сначала trustworthy shell, потом premium differentiators.
- Architectural laws из `context_synthesis.md`, `docs/ARCHITECTURE.md` и ADR обязательны, а не рекомендательны.
- Нельзя обходить ADR-004: publish flows не должны обходить review/version/audit discipline.
- Нельзя нарушать ADR-002: Hebrew NLP runtime должен оставаться отдельным слоем, а не расползаться по FastAPI routes и application shell.
- Нельзя размывать ADR-003: `ContentPackage` остаётся первичным aggregate в content spine.
- Нельзя размывать ADR-005: role-specific/object-centric IA остаётся governing rule для surface expansion.

## Merge-Gate Reminder
Минимум для перевода patch в `verified`:
- `pytest` green по релевантному scope;
- `ruff check .` green;
- `ruff format --check .` green;
- runtime import/app startup green для app-impacting patches;
- smoke/API behavioural verification для HTTP-facing patches;
- документация baseline синхронизирована.

При изменении baseline должны быть проверены и при необходимости обновлены:
- `README.md`
- `docs/GAP_ANALYSIS.md`
- `docs/ARCHITECTURE.md`
- `docs/SETUP_GUIDE.md`
- соответствующий ADR, если изменена архитектурная граница.
