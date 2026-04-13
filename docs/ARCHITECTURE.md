# Architecture — Hebrew-first EdTech Platform

## Architecture Decision: Balanced Modernization
Базовая стратегия: локальный Hebrew-first anchor (морфология/никуд/неоднозначность/объяснения) + controlled cloud escalation для редких/тяжёлых случаев. Цель: предсказуемое качество и управляемые риски (privacy/стоимость/согласованность), при сохранении возможности усиливаться frontier-моделями там, где это даёт измеримый выигрыш.

См. ADR: [ADR-001](ADR/ADR-001-balanced-modernization.md).

## Current State (after PROMPT 8)
Фактическое состояние зафиксировано в [docs/GAP_ANALYSIS.md](GAP_ANALYSIS.md) и исходном step-артефакте [gap_analysis.md](../gap_analysis.md):
- Alembic baseline добавлен (`alembic/`, `alembic.ini`, versioned migrations).
- Есть domain entities/policies, DTO, contracts.
- Infra слой после PROMPT 6–7: ORM relationships, async repositories, concrete `SQLAlchemyUnitOfWork`, runtime import/smoke проверены.
- Async integration baseline подтверждён на SQLite (`aiosqlite`): commit/rollback, CRUD, relationship eager loading, cascade, m2m, self-reference, composite key.
- Application shell теперь runnable: `app/config.py`, `app/container.py`, `app/app_factory.py`, `app/main.py`, `api/v1/*`, shared dependencies, middleware, API smoke tests.
- UI/UX delivery логика теперь считается частью architecture execution baseline: workspaces, navigation model и Hebrew-first interaction rules не относятся к “потом будет frontend”; canonical execution framing зафиксирован в `docs/UI_UX_EXECUTION_PLAN.md`.
- Первые real surfaces уже существуют как server-rendered Student Reading Workspace, Teacher Authoring Workspace и Reviewer/Governance Workspace над verified contracts; это production slices, а не mock/demo shells.
- Эти три surfaces теперь stitched общей package-level lifecycle visibility: review status, publish consequence, assignment reach и learner feedback loop видны across roles.
- Learning loop теперь включает базовый repeatable SRS queue и learner-facing next-action resolution; это уже application behaviour, а не только schema presence.
- Surface honesty states, deeper operational side panels и первый operational provenance/confidence slice теперь уже runtime-backed внутри текущих shells.
- Repeatable quality gate и deterministic manual QA fixtures теперь входят в execution baseline, а не остаются ad hoc operational memory.
- Course/cohort/admin operational APIs and server-rendered institutional surfaces теперь входят в current mainline boundary.
- Shared search/retrieval boundary теперь explicit: deterministic lexical search, deep-link rules and retrieval traces are runtime-backed.
- Evaluation/evidence preparation now exists as an explicit current-mainline ledger/smoke layer, but it still does not activate future Hebrew runtime adapters.
- Code-level prep layer for future NLP/pipeline/speech/retrieval/integration adapters now exists (`app/contracts/`, `app/adapters/`, `docs/NLP_PIPELINE_SPEECH_STACK_PREP.md`), but these families remain `prep_only`.
- Полностью отсутствуют только real NLP/AI/document/speech runtime activation and product-complete service layer поверх собранной HTTP boundary.

## Immediate Focus (post-PROMPT 8)
Следующий приоритет: углублять application/service layer, не расширяя NLP/speech слой раньше времени.
1. Service completeness (`course`, `learning_state`, `analytics` и смежные orchestration gaps).
2. API truth tests beyond smoke.
3. Operational hardening: repeatable bootstrap, migrations discipline, stricter merge gate.
4. Multi-role service continuity и deeper premium trust surfaces над уже stitched student/teacher/reviewer shells.
5. Tactical horizon after current shell hardening: `course/cohort/admin`, `search/retrieval` и evaluation/evidence preparation before runtime NLP/document/speech tracks.

## Target State (14 logical services)
Ниже границы логических сервисов. На старте они могут жить в modular monolith, но boundaries должны соблюдаться (responsibility и anti-responsibility).

1. **Identity/Access**
Responsibility: users/roles/permissions/mode resolution.
Anti-responsibility: course/content/NLP/ocr.
2. **Course & Cohort**
Responsibility: course/module/lesson/cohort/assignments/publish targets.
Anti-responsibility: morphology/translation/OCR.
3. **Content Package**
Responsibility: source documents, packages, text units, package lifecycle.
Anti-responsibility: linguistic inference beyond storing links.
4. **Document Pipeline**
Responsibility: ingest, OCR, layout/reading order, segmentation, parse confidence, tables.
Anti-responsibility: pedagogy logic, SRS.
5. **Hebrew NLP Core**
Responsibility: tokenization/morphology/lemma/nikud/ambiguity artifacts + confidence.
Anti-responsibility: “LLM as black box без оценок”.
6. **Bilingual Mediation**
Responsibility: he↔ru translation, alignment, simplification, RU explanations.
Anti-responsibility: publish decisions.
7. **Glossary/Termbase**
Responsibility: scopes, entries, precedence, provenance, phrase bank.
Anti-responsibility: silently overriding teacher choices.
8. **Exercise & Assessment**
Responsibility: exercise sets/items, grading schema, assessment templates.
Anti-responsibility: direct NLP implementation.
9. **Review & Governance**
Responsibility: queues, review bundles, decisions, gates, audit trail, version compare.
Anti-responsibility: bypassing human approval for publish.
10. **Learning State/SRS**
Responsibility: learning events/state, SRS queue, next action.
Anti-responsibility: content authoring.
11. **Retrieval/Search**
Responsibility: indexing, query, rerank, traces, citations/faithfulness hooks.
Anti-responsibility: changing truth of content.
12. **Speech**
Responsibility: TTS/STT/pronunciation support.
Anti-responsibility: core content lifecycle.
13. **Evaluation/Observability**
Responsibility: golden sets, regression gates, metrics, provider logs, dashboards.
Anti-responsibility: subjective “качество на глаз”.

Current implementation note:
- retrieval/search currently runs as deterministic lexical baseline with future vector/rerank slot, not as active embedding runtime;
- evaluation currently runs as prep slice over shell/search/governance evidence, not as full Hebrew runtime quality layer.
14. **AI Provider Router**
Responsibility: policy-based routing, quotas/cost, fallbacks, logging.
Anti-responsibility: direct model calls bypassing router/logs.

## Layered Architecture
### Presentation
FastAPI routes и будущие role-specific surfaces как boundary layer. Валидация входа, auth, DTO, surface-specific payload contracts.

### Application
Services + use-cases. Оркестрация workflows, транзакционные границы (UoW), enforcement policies.

Current note:
- application layer уже отвечает не только за CRUD/use-cases, но и за shell honesty states, lifecycle summary enrichment и operational trust markers;
- future Hebrew NLP confidence не должен смешиваться с текущим operational confidence.

### Domain
Entities, policies, events. Hebrew-first инварианты (review gate, ambiguity rules, glossary precedence).

### Infrastructure
DB (SQLAlchemy models, repositories, migrations), external adapters (OCR/NLP/LLM/speech), observability.

## UX Delivery Boundary
UI/UX в этом проекте не является декоративным слоем над API. Это часть product architecture:
- role-based workspaces являются operational boundaries;
- object-centric navigation определяет how objects, routes and payloads compose into surfaces;
- Hebrew-first interaction rules определяют shape of payloads, provenance/confidence exposure и split-view logic;
- review/governance обязаны быть видимыми в UX, а не только в backend state.

Практическое следствие:
- нельзя откладывать workspace contracts “до frontend-фазы”;
- нельзя строить disconnected frontend strategy поверх случайных API payloads;
- нельзя делать visual polish раньше trustworthy shell, но и нельзя оставлять UX architecture вне delivery control plane.

## Data Flow (3 core flows)
### Document ingest flow (Teacher)
Import → (OCR/layout/segmentation) → draft package → attach text units → glossary candidates → review bundle → approve → publish.

### Student learning flow
Open reading workspace → click token → morphology/lemma/nikud/ambiguity → practice (SRS) → learning events → next action.

### Review/publish flow
Create review bundle → assign → submit decision → write audit events → materialize artifact_version → publish gates.

## Database Schema Overview (by category)
- Security/users: `organization`, `user_account`, `role`, `user_role`
- Courses: `course`, `module`, `lesson`, `cohort`, `cohort_member`
- Content: `source_document`, `document_segment`, `content_package`, `text_unit`
- Hebrew NLP: `lemma`, `token`, `word_form_analysis`, `diacritized_form`, `ambiguity_flag`
- Glossary: `glossary_scope`, `glossary_entry`, `phrase_bank_entry`, `term_candidate`
- Exercises/Review: `exercise_set`, `exercise_item`, `review_bundle`, `review_comment`, `review_decision`, `artifact_version`, `audit_event`
- Assignments: `assignment`, `submission`
- Learning state: `learning_state`, `learning_event`, `srs_card`
- Search/traces: `search_index_job`, `retrieval_trace`
- Eval/provider logs: `evaluation_run`, `provider_invocation_log`

## Hebrew-First Architecture Layer
Hebrew-first требования реализуются не “в UI тексте”, а системно:
- Нормализация/рендеринг: стабильные RTL/LTR split panes, safe Unicode normalization (без потери никуд).
- Морфология/никуд/омография: отдельный service boundary + confidence artifacts + review workflow для low-confidence.
- Current operational confidence layer:
  reviewed/not reviewed, publishable/blocked, fresh/stale, audit complete/incomplete, glossary ready/not ready.
- Future Hebrew NLP confidence layer:
  morphology/nikud/ambiguity/OCR/retrieval confidence after EP-007/EP-008 activation.
- Quality gates: morphology/nikud gate, OCR reading-order gate, glossary consistency gate, bilingual alignment gate, retrieval faithfulness gate.
- UX rule: surfaces должны явно показывать role context, object context, confidence/provenance и publish/review state там, где это влияет на trust и pedagogical action.

## Parallel Modernization Boundary
Recommendations по Docling, retrieval, OCR pilots, Hebrew NLP pilots, speech pilots и provider/router prep зафиксированы как parallel lab track в [AI_NLP_MODERNIZATION_TRACK.md](AI_NLP_MODERNIZATION_TRACK.md).

Это не меняет текущую runtime boundary:
- mainline остаётся application shell + services + current operational trust layer;
- lab track не должен создавать illusion, что Hebrew NLP runtime уже стал active mainline scope.
- prep-only adapter families inside repo also must not создавать такую иллюзию.
