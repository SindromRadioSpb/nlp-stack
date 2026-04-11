# Gap Analysis — Starter Packs v0.1.0 vs v0.2.0

## Status Update (2026-04-11, local repository baseline)
Ниже по документу есть историческое сравнение starter packs. Для текущего репозитория после выполнения PROMPT 6–7 актуально:
- ORM relationships реализованы (`infra/db/models/*`).
- Repositories закрыты до full async CRUD baseline (`infra/db/repositories/*`).
- Concrete async UoW реализован (`infra/db/unit_of_work.py`).
- Добавлены async integration tests на SQLite/aiosqlite (`tests/integration/test_uow_repositories_async.py`, 4 passing tests).
- После PROMPT 8 добавлены Alembic baseline, `app/config.py`, `app/container.py`, `app/app_factory.py`, `app/main.py`, `api/v1/*`, middleware/dependencies и API integration smoke (`tests/integration/test_api_smoke.py`).

Это обновление приоритетнее исторических формулировок “без relationships / partial repo / incomplete UoW / нет application/API layer”.

**Archives analyzed**
- `E:\projects\NLP-stack\Подготовка\4. hebrew_first_starter_pack.zip` (v0.1.0)
- `E:\projects\NLP-stack\Подготовка\5. hebrew_first_starter_pack_v2_full.zip` (v0.2.0)

**Extracted roots (local temp)**
- v0.1.0: `C:\Users\lletp\AppData\Local\Temp\nlp-stack-starterpacks-7ba672dffb3c42ada370b5b1029bd9d5\v0.1.0\hebrew_first_starter_pack`
- v0.2.0: `C:\Users\lletp\AppData\Local\Temp\nlp-stack-starterpacks-7ba672dffb3c42ada370b5b1029bd9d5\v0.2.0\hebrew_first_starter_pack`

## Layer 1: SQL Migrations
**Наличие:** есть в обеих версиях: `infra/db/migrations/*.sql` (10 файлов).

**Полнота по ожидаемым таблицам (из Implementation Pack v2: 001..010):** во всех 10 миграциях v0.1.0 и v0.2.0 найдено 100% ожидаемых `CREATE TABLE` (38 таблиц суммарно).

**Согласованность:** на уровне “наличие таблиц” миграции согласованы; но это raw SQL, без Alembic runner, без транзакционной/версионной обвязки миграций.

## Layer 2: Domain Entities
**Наличие:** есть в обеих версиях: `app/domain/entities.py` и `app/domain/policies.py`.

**Покрытие SQL сущностей:** domain entities представлены как dataclass слой, но в стартер-паках отсутствует слой Application (use cases, DI, API), поэтому domain пока используется точечно через сервисы/DTO.

**Relationship-эквиваленты:** как ожидаемо, dataclass не содержит `.relationship()` (это ORM-уровень); в v0.2.0 ORM models присутствуют отдельно.

**Policies tests:** unit-тесты политик присутствуют (см. `tests/unit/test_domain_policies.py`, `tests/unit/test_review_gate_policy.py`, `tests/unit/test_assignment_snapshot_policy.py`, `tests/unit/test_glossary_scope_resolution.py`) в обеих версиях.

## Layer 3: DTO Layer
**Наличие:** есть в обеих версиях: `app/dto/*.py` (content/nlp/glossary/review/learning/assignments/common).

**Constraints/валидация:** DTO используют Pydantic (по стилю), но слой “входная валидация на границе системы” отсутствует из-за отсутствия API layer; часть ограничений живёт только в SQL/политиках/сервисах.

## Layer 4: Contracts (Protocols)
**Наличие:** есть в обеих версиях: `app/contracts/*.py`.

**Completeness vs service blueprint:** контракты есть, но в реализации стартер-паков нет runtime сервисов для `document_pipeline`, `hebrew_nlp_core`, `bilingual_mediation`, `ai_provider_router` (есть только интерфейсы/DTO).

**Interface-only:** да, Protocol-only слой по ожидаемому паттерну (ellipsis внутри Protocol не считается “stub” сам по себе).

## Layer 5: Services
**Наличие:** есть в обеих версиях: `app/services/*.py`.

Оценка по файлам (v0.1.0 и v0.2.0 имеют одинаковую картину, кроме того что в v0.2.0 появился infra слой ORM/repositories/scripts):
- `app/services/content_package_service.py` — **partial** (работает через UoW; покрывает создание пакета, upsert text_units, смену статуса).
- `app/services/glossary_service.py` — **partial** (extract candidates через extractor, create/approve/resolve; но extractor внешний и не входит в стартер-пак как Hebrew NLP).
- `app/services/review_service.py` — **partial** (create/assign/decision/diff с внешним diff_engine).
- `app/services/assignment_service.py` — **partial** (publish с domain policies; зависит от `artifact_versions` и UoW).
- `app/services/search_service.py` — **partial** (зависит от внешних indexer/reranker; пишет trace/job).
- `app/services/learning_state_service.py` — **stub**: пустая персонализация/SRS (например, `return []` на `build_srs_queue`, строка 17).
- `app/services/analytics_service.py` — **stub**: “каркас” без логики (`track_event` только сохраняет в `_`, строка 7).
- `app/services/course_service.py` — **stub**: только `__init__` с `pass` (строка 8).

## Layer 6: ORM Models (v5 only)
**v0.1.0:** отсутствует директория `infra/db/models/` (полностью отсутствует слой ORM).

**v0.2.0:** присутствует `infra/db/models/*.py`:
- `auth_models.py`, `course_models.py`, `content_models.py`, `nlp_models.py`, `glossary_models.py`, `review_models.py`, `assignment_models.py`, `learning_models.py`, `telemetry_models.py`.

**Relationships (current repository):** реализованы на уровне ORM-моделей, включая связи для auth/content/review/assignment/learning.

**`__repr__`, `__table_args__`:** присутствие не проверялось как обязательное; по факту слой ориентирован на минимальный bootstrap/schema.

## Layer 7: Repositories (v5 only)
**v0.1.0:** отсутствует директория `infra/db/repositories/` (полностью отсутствует слой репозиториев).

**v0.2.0 (historical pack):** присутствует `infra/db/repositories/*.py`:
- `content_package_repository.py` — **partial** (есть CRUD-подмодули для `SourceDocument`, `DocumentSegment`, `TextUnit`, `ContentPackage`).
- `glossary_repository.py` — **partial** (есть scopes/entries/phrase bank/term candidates).
- `review_repository.py` — **partial** (review bundles/decisions/artifact_versions/audit).
- `assignment_repository.py` — **partial**.
- `learning_repository.py` — **minimum** (только `get_state`, без write-path/event log/SRS).
- `search_trace_repository.py` — **partial** (trace + job).
**Current repository (post PROMPT 7):** `course_repository.py` и остальные репозитории заполнены async CRUD-методами и участвуют в integration tests.

## Layer 8: Unit of Work
**v0.1.0:** `infra/db/unit_of_work.py` — **Protocol-only** (только интерфейсы репозиториев + `UnitOfWork`), без concrete implementation и wiring.

Stub-маркеры в v0.1.0:
- `infra/db/unit_of_work.py:8..91` — ellipsis в методах Protocol (например, `commit/rollback` на строках 90-91).

**v0.2.0:** `infra/db/unit_of_work.py` — **Protocol + concrete**:
- `class UnitOfWork(..., Protocol)` (строка 103)
- `class SQLAlchemyUnitOfWork` (строка 122): создаёт `Session`, wire-ит репозитории и реализует `commit/rollback`.

Current repository: concrete async UoW используется как основной runtime слой доступа к данным; поведение commit/rollback/reuse покрыто integration tests.

## Layer 9: Scripts (v5 only)
**v0.1.0:** директории `scripts/` нет.

**v0.2.0:** есть 3 скрипта:
- `scripts/bootstrap_dev.py` — создаёт SQLite schema через `Base.metadata.create_all()` (dev bootstrap).
- `scripts/seed_demo_data.py` — создаёт demo org/users/roles/course/module/lesson + базовые объекты (seed).
- `scripts/run_smoke_iteration1.py` — end-to-end smoke: create package → attach text_units → glossary candidate/approve → review bundle/decision → publish assignment (использует fake extractor/diff engine).

## Layer 10: Tests
**Наличие:** в обеих версиях есть `tests/unit`, `tests/integration`, `tests/regression`.

**Категории:**
- Unit: доменные политики и glossary scope resolution.
- Integration: сервисные flows на фейковом UoW (пример: `tests/integration/test_document_to_package_flow.py`).
- Regression: “gates” (morphology/glossary consistency/OCR reading order/retrieval faithfulness) как тестовые заглушки под будущие реальные адаптеры.

**Конкретные “stub-like” маркеры:**
- `tests/integration/test_document_to_package_flow.py:20` — `raise NotImplementedError` в FakeRepo.get (не используется в тесте, но остаётся маркером незавершённого fake).

## Чего НЕТ (по факту в v0.2.0)
Компоненты полностью отсутствуют в историческом starter pack v0.2.0 (и, соответственно, в v0.1.0):
- [ ] NLP implementation (tokenizer/morphology/diacritics) как реальные адаптеры/сервисы: нет `ai/` и нет `document_pipeline/`.
- [ ] AI/LLM provider integration: нет router runtime, нет provider clients, нет конфигурации quotas/cost routing.
- [ ] Translation/simplification service: нет runtime модуля bilingual mediation.
- [x] API layer (current repository): `api/v1/*`, `app/main.py`, FastAPI factory и shared dependencies уже реализованы.
- [x] Application factory / DI container (current repository): `app/container.py` и app bootstrap уже реализованы.
- [x] Configuration management (current repository): `app/config.py`, root `.env.example`, `app/.env.example` уже есть.
- [x] Authentication/authorization middleware (current repository): skeleton dependencies/middleware уже есть, но auth model остаётся минимальным.
- [ ] CLI entrypoint: отсутствует.
- [ ] Logging/observability infra как runtime (есть таблицы/аудит репозиторий, но нет системной конфигурации логов/трейсинга).
- [ ] Alembic migration runner: есть raw SQL, но нет Alembic.
- [ ] Docker/CI-CD: отсутствуют.

## Пустые `__init__.py` (все)
**v0.1.0 (8):**
- `app/__init__.py`
- `app/contracts/__init__.py`
- `app/domain/__init__.py`
- `app/dto/__init__.py`
- `app/services/__init__.py`
- `infra/__init__.py`
- `infra/db/__init__.py`
- `tests/__init__.py`

**v0.2.0 (10):** всё из v0.1.0 +:
- `infra/db/models/__init__.py`
- `infra/db/repositories/__init__.py`

## Gap Table
Статусы: `complete` | `partial` | `stub` | `missing`.

| Слой | Файл | v4 Статус | v5 Статус | Ожидаемый (из impl pack) | Gap |
|---|---|---|---|---|---|
| SQL Migrations | `infra/db/migrations/*.sql` | complete | complete | complete | 0 |
| Domain Entities | `app/domain/entities.py` | partial | partial | complete | + |
| Domain Policies | `app/domain/policies.py` | partial | partial | complete | + |
| DTO Layer | `app/dto/*.py` | partial | partial | complete | + |
| Contracts/Protocols | `app/contracts/*.py` | partial | partial | complete | + |
| Services | `app/services/content_package_service.py` | partial | partial | partial | 0 |
| Services | `app/services/glossary_service.py` | partial | partial | partial | 0 |
| Services | `app/services/review_service.py` | partial | partial | partial | 0 |
| Services | `app/services/assignment_service.py` | partial | partial | partial | 0 |
| Services | `app/services/search_service.py` | partial | partial | partial | 0 |
| Services | `app/services/learning_state_service.py` | stub | stub | partial | + |
| Services | `app/services/analytics_service.py` | stub | stub | partial | + |
| Services | `app/services/course_service.py` | stub (`:8 pass`) | stub (`:8 pass`) | partial | + |
| ORM Models | `infra/db/models/*` | missing | partial (исторически) | complete | **current repo: ~90%** |
| Repositories | `infra/db/repositories/*` | missing | partial (исторически) | complete | **current repo: ~90%** |
| Unit of Work | `infra/db/unit_of_work.py` | stub (Protocol-only) | partial (исторически) | complete | **current repo: ~90%** |
| Scripts | `scripts/*` | missing | partial | partial | 0 |
| Tests | `tests/*` | partial | partial | partial | 0 |
| Application Layer | `app/config.py`, `app/container.py`, `app/main.py` | missing | missing (historical) | complete | **current repo: runnable baseline** |
| API Layer | `api/v1/*.py` | missing | missing (historical) | complete | **current repo: runnable baseline** |
| NLP/AI Adapters | `ai/*`, `document_pipeline/*` | missing | missing | partial (at least adapters) | +++ |

## Readiness Assessment
Проценты обоснованы конкретными missing items (слои “построить можно”, но end-to-end приложения пока нет).

| Слой | Готовность % | Комментарий |
|---|---:|---|
| SQL Migrations | 93–96% | Полные raw SQL (38 таблиц), но нет Alembic runner/версирования миграций |
| Domain Entities | 68–74% | Есть сущности/поля, но нет строгой типизации/инвариантов и нет полного соответствия всем таблицам/flows |
| Domain Policies | 78–84% | Политики описаны и тестируются, но enforcement не интегрирован в системный workflow (нет API/app layer) |
| DTO Layer | 82–88% | DTO широкие, но нет boundary-валидации на API layer |
| Contracts/Protocols | 72–79% | Есть базовые contracts, но отсутствуют runtime сервисы/adapters и часть контрактов |
| Services | 58–66% | Есть рабочие сервисы для content/glossary/review/assignment/search; learning/analytics/course — stubs |
| ORM Models | 84–92% | Для текущего репозитория relationships реализованы и проходят integration-path проверки |
| Repositories | 84–92% | Async CRUD + специализированные методы покрыты integration tests |
| Unit of Work | 84–92% | Concrete async UoW используется как основной runtime механизм транзакций |
| Scripts | 72–81% | Dev bootstrap/seed/smoke есть и runnable, но это не production CLI |
| Tests | 63–72% | Есть unit/integration/regression каркас, но нет API/app тестов и real NLP/document pipeline тестов |
| **Application Layer** | 55–68% | В текущем репозитории есть runnable bootstrap/config/DI/FastAPI wiring, но product-complete application layer ещё не достигнут |
| **NLP/AI Adapters** | 0–5% | **Полностью отсутствует**: нет ai/document_pipeline runtime |
| **API Layer** | 55–68% | В текущем репозитории есть FastAPI routes/auth skeleton/middleware + API smoke, но coverage пока smoke-level |
