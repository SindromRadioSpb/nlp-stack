# UI/UX Execution Plan — Hebrew-first EdTech Platform

## Purpose
`docs/UI_UX_EXECUTION_PLAN.md` переводит стратегию workspaces и Hebrew-first UX в управляемый execution-plan.

Документ не дублирует:
- `docs/ARCHITECTURE.md`, который задаёт system boundaries;
- `docs/ROADMAP.md`, который задаёт iteration horizon;
- `docs/EPIC_PATCH_REGISTER.md`, который управляет epic/patch execution.
- `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`, который переводит эту execution-логику в implementation-facing module/screen blueprint.

Этот документ используется так:
- как canonical reference для workspace delivery;
- как основа для UI/API contract decisions;
- как anti-drift слой против backend-only planning;
- как проверка, что будущие surfaces остаются role-based, object-centric и Hebrew-first.

Связь документов:
- `docs/UI_UX_EXECUTION_PLAN.md` = control-plane, rules, contracts, acceptance framing
- `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md` = module/screen handoff layer for future implementation
- research docs = premium product direction and integration policy

## Governing Principles
- **Role-based workspaces**
  Student, Teacher, Reviewer, Course/Admin и Shared surfaces не должны сливаться в один универсальный экран.
- **Object-centric IA**
  Навигация строится вокруг объектов и их связей, а не вокруг menu-only taxonomy.
- **Hebrew-first rendering and interaction**
  RTL/LTR, nikud, ambiguity, mixed-script, provenance и split-view должны проектироваться как first-class constraints.
- **Split-view by default**
  Для bilingual и document-heavy workflows split panes являются базовым примитивом, а не optional enhancement.
- **Progressive disclosure**
  Novice и expert depth должны быть разными режимами одной системы, а не разными продуктами.
- **Premium clarity over feature clutter**
  Premium UX = высокий контроль и низкая визуальная энтропия, а не больше функций на экране.
- **Review/governance visible in UX**
  Version, review state, confidence, provenance и publish discipline должны быть видимы в surface logic.
- **No one-screen-for-all-roles**
  Это governing rule, а не preference.

## Role-Based Workspace Map
| Workspace | Primary Roles | Core Purpose | Primary Objects | Notes |
|---|---|---|---|---|
| Student Workspace | Student novice/intermediate/advanced | Читать, понимать, практиковать, повторять, сдавать | `ContentPackage`, `TextUnit`, `Token`, `Lemma`, `Assignment`, `LearningState`, `SRSCard` | Должен иметь novice/expert depth without clutter collapse. |
| Teacher Authoring Workspace | Teacher, bilingual teacher, methodist | Импортировать, адаптировать, создавать, публиковать | `SourceDocument`, `ContentPackage`, `GlossaryEntry`, `ExerciseSet`, `Assignment`, `Course` | Это operational workspace, а не CRUD-набор экранов. |
| Reviewer / Governance Workspace | Reviewer, editor, QC | Проверять, сравнивать, утверждать, отклонять | `ReviewBundle`, `ArtifactVersion`, `AuditEvent`, `GlossaryEntry`, `ContentPackage` | Governance должна быть видна, а не спрятана. |
| Course / Admin / Library Surfaces | Admin, curator, methodist, teacher | Управлять курсами, когортами, ролями, библиотекой и политиками | `Course`, `Module`, `Lesson`, `Cohort`, `Role`, `LibraryAsset`, `Scope` | Это отдельный operational stratum. |
| Shared Surfaces | All roles | Поиск, контекст, deep links, activity, help | `SearchResult`, `ContextPanel`, `Notification`, `Activity` | Shared не означает generic. |

## Screen / Surface Inventory

### P0 Surfaces
| Surface | Workspace | Why P0 |
|---|---|---|
| Student Home / Continue Learning | Student | Нужен для activation и continuity. |
| Reading Workspace | Student | Это launch-critical learning loop surface. |
| Token / Morphology Drilldown | Student | Hebrew-first differentiator already implied by architecture. |
| Review / SRS Surface | Student | Повторение и “next action” должны быть видимы в UX, даже если SRS engine ещё не полный. |
| Teacher Import / Package Creation Surface | Teacher | Нужен для package-centric content flow. |
| Teacher Adaptation / Glossary Surface | Teacher | Билингвальная adaptation logic не должна жить только в API. |
| Review Inbox / Decision Surface | Reviewer | Mandatory review gates требуют собственной рабочей поверхности. |
| Assignment Publish Surface | Teacher | Publish discipline должна быть operationally visible. |

### P1 Surfaces
| Surface | Workspace | Why P1 |
|---|---|---|
| Writing Workspace | Student | Зависит от service completeness и feedback logic. |
| Speaking / Listening Surface | Student | Нужен позже, после trustworthy shell. |
| Course Designer | Teacher / Methodist | Требует course/admin maturity. |
| Cohort Dashboard | Teacher / Admin | Зависит от analytics и admin ops. |
| Confidence / Provenance Side Panel | Student / Teacher / Reviewer | Нужен как premium trust surface. |
| OCR Correction Surface | Teacher / Reviewer | Зависит от document pipeline runtime. |

### P2 Surfaces
| Surface | Workspace | Why P2 |
|---|---|---|
| Advanced Study Mode | Student expert | После зрелого Hebrew runtime. |
| Technical Hebrew Vertical Workbench | Student / Teacher / Reviewer | После termbase and document pipeline maturity. |
| Provider / Policy Console | Admin | После provider router runtime. |
| Speech Operations Surface | Student / Teacher | После speech/runtime maturity. |

## Navigation Model

### Governing Object-Centric Flow
`content -> linguistic -> pedagogical -> assignment -> review -> analytics`

### Meaning of the Model
- **content**
  `SourceDocument`, `ContentPackage`, `TextUnit`
- **linguistic**
  `Token`, `Lemma`, `WordFormAnalysis`, `DiacritizedForm`, `GlossaryEntry`, ambiguity/confidence artifacts
- **pedagogical**
  adaptation, explanations, exercise sets, progression, learner-facing structure
- **assignment**
  publishable learning units, due dates, cohort targeting, grading modes
- **review**
  review bundle, version compare, decision, audit, confidence escalations
- **analytics**
  progress, weak spots, workload, content reuse, policy visibility

### Navigation Rules
- Primary routing and deep links должны открывать объект в правильном workspace context.
- Context panel должен показывать соседние слои объекта без menu detour.
- Student navigation не должна раскрывать teacher/reviewer complexity по умолчанию.
- Teacher/reviewer navigation должна поддерживать batch movement across objects.
- Review state, version state и publish state должны быть видимы рядом с объектом, а не вынесены в далёкий admin layer.

## Hebrew-First Interaction Rules

### RTL/LTR
- Hebrew panes рендерятся как RTL-first regions.
- RU/EN panes рендерятся как LTR-first regions.
- Mixed-script текст тестируется как first-class case, а не как edge-case.
- Numbers, code, formulas, URLs и references не должны ломать contextual continuity.

### Nikud Handling
- Никуд не удаляется silently.
- UI должен различать:
  - `source_text_he`
  - `adapted_text_he`
  - optionally diacritized representations
- Никуд отображается как semantic aid, а не как purely decorative layer.

### Ambiguity Surfaces
- Омография и ambiguity должны быть видимы через confidence/provenance surfaces.
- Low-confidence interpretation не может выглядеть как final truth.
- Review override должен быть видимым operational action.

### Mixed-Script Stability
- Hebrew + Russian + Latin + numerics должны сохранять layout stability.
- Document-heavy scenarios с mixed directionality проектируются заранее, не post-factum.

### Split-View Rules
- Reading/adaptation/review surfaces используют split-view как базовый pattern.
- Split panes должны поддерживать strong contextual continuity: text, glossary, analysis, notes, provenance.

### Typography and Density
- Novice surfaces: larger Hebrew typography, lower density, clear next action.
- Expert surfaces: higher density, more visible metadata, faster transitions.

### Provenance / Confidence Exposure
- Provenance и confidence не должны быть скрыты в advanced-only settings там, где они влияют на trust.
- Для reviewer и teacher surfaces эти сигналы должны быть operationally actionable.

## Premium UX Requirements
| Requirement | Meaning |
|---|---|
| Predictable workflows | Пользователь понимает, что происходит сейчас, что будет дальше и что блокирует publish/use. |
| Low cognitive clutter | На поверхности только релевантные действия и данные для текущей роли и объекта. |
| Deterministic review flows | Review/approve/reject/version logic ясна и повторяема. |
| Graceful empty/loading/error states | Пустые, ожидательные и failure states проектируются как часть продукта, а не как leftovers. |
| Keyboard / power-user ergonomics | Teacher/reviewer/pro users не должны страдать от mouse-only SaaS friction. |
| Clear version/review/publish visibility | Governance state всегда виден рядом с объектом. |
| Robust document-heavy handling | Длинные тексты, документы, split panes и mixed-script content должны вести себя устойчиво. |
| Explainability where needed | Teacher/reviewer и advanced student получают достаточное объяснение без narrative overload. |

## Workspace Contracts

### Student Workspace Contract
- Workflow contract (`PATCH-038`):
  `ContentPackage -> TextUnit -> Token/Lemma -> Assignment/LearningState`
- Primary loop:
  continue learning -> open `ContentPackage` -> traverse `TextUnit` sequence -> drill down into `Token/Lemma` -> execute assignment/review action -> persist `LearningState` -> return to next action
- Core visible states:
  package publication state, unit progression, ambiguity/confidence state, assignment state, learning-state next action
- Required payload alignment:
  reading payload must carry `package_id`, ordered units, per-unit bilingual fields, linguistic references, assignment linkage, and learner progress pointers
- Anti-patterns:
  teacher CRUD controls, reviewer queue logic, admin config noise

### Teacher Authoring Workspace Contract
- Workflow contract (`PATCH-039`):
  `SourceDocument -> ContentPackage -> Glossary -> ExerciseSet -> Assignment`
- Primary loop:
  import `SourceDocument` -> build/adapt `ContentPackage` -> curate `Glossary` -> assemble `ExerciseSet` -> prepare `Assignment` and publish gate inputs
- Core visible states:
  source ingestion state, package lifecycle, glossary readiness, exercise readiness, publish blockers
- Required payload alignment:
  authoring payloads must preserve source-document provenance, package status, glossary readiness signals, and assignment publish prerequisites
- Anti-patterns:
  generic entity forms without workflow continuity

### Reviewer / Governance Workspace Contract
- Workflow contract (`PATCH-040`):
  `ReviewBundle -> ArtifactVersion -> Decision -> AuditEvent`
- Primary loop:
  open `ReviewBundle` queue -> inspect `ArtifactVersion` diff/context -> take `Decision` -> verify resulting `AuditEvent` and publish consequence
- Core visible states:
  status, severity, assignee, version relation, publish consequence
- Required payload alignment:
  review payloads must expose version lineage, decision preconditions, provenance/confidence markers, and generated audit event metadata
- Anti-patterns:
  review state hidden behind low-signal metadata or disconnected admin paths

### Course / Admin / Library Contract
- Primary loop:
  structure resources -> bind cohorts/roles -> manage scopes -> monitor operational status
- Core visible states:
  ownership, scope, lifecycle, assignment relation, reuse viability
- Anti-patterns:
  content and governance states detached from administrative actions

## UI/API Contract Rules
- API payloads уже сейчас должны формироваться с учётом будущих surfaces, а не только transport convenience.
- Current shell payloads должны стабильно поддерживать:
  - reading surface
  - review surface
  - assignment publish surface
  - course surface
- UI/API contracts обязаны уважать object-centric flow:
  package payload не должен терять linguistic/pedagogical/review context, если surface этого требует.
- Hebrew-first payload rules:
  - отдельные поля для Hebrew and aligned RU content;
  - явные confidence/ambiguity/provenance fields там, где это влияет на UX;
  - status/review/publish fields не могут быть implicit-only.
- Нельзя строить disconnected frontend strategy, которая позже потребует переламывать payload model.

### Current Runtime Support Snapshot (post trust/perf hardening)
- `Student reading workspace surface`:
  runtime now includes a first production server-rendered student home + reading workspace slice over the verified reading API boundary.
- `Reading package payload`:
  runtime покрывает `package_id`, `status`, `review_state`, `target_level`, что уже поддерживает основные reading workspace state gates.
- `Reading units payload`:
  runtime покрывает `text_unit_id`, `package_id`, `unit_order`, Hebrew/RU text fields для split-view continuity.
- `Learning progress payload`:
  runtime покрывает `completion_percent`, `current_text_unit_id`, `next_recommended_action` и actor-boundary checks.
- `Learning events payload`:
  runtime покрывает `event_type`, `event_payload`, learner/package binding; это база для analytics и SRS evolution.
- `SRS queue payload`:
  runtime покрывает due queue, review action и next-action continuity через `srs_card`, learner-bound APIs и student workspace widgets.
- `Teacher authoring context payload`:
  runtime покрывает `source_ingestion_state`, `glossary_readiness`, `assignment_publish_prerequisites` через dedicated authoring-context endpoint.
- `Teacher authoring workspace surface`:
  runtime now includes a first production server-rendered teacher home + package workspace shell over the verified authoring-context boundary.
- `Reviewer governance context payload`:
  runtime покрывает `version_lineage`, `decision_preconditions`, `latest_decision`, `audit_event_types_recent` через dedicated bundle-context endpoint.
- `Reviewer governance workspace surface`:
  runtime now includes a first production server-rendered reviewer home + governance bundle shell over the verified reviewer-context boundary.
- `Course/admin workspace surfaces`:
  runtime now includes server-rendered course home, course workspace, cohort workspace and admin/library surface over institutional APIs.
- `Shared search surface`:
  runtime now includes shared search results surface, role-safe deep links and context panel endpoint over deterministic lexical retrieval.
- `Remaining alignment gaps`:
  advanced provenance/confidence depth и deeper premium panels остаются следующим шагом, но base operational trust slice, institutional breadth and shared search are already on runtime.
- `Surface honesty state DTOs`:
  runtime now carries explicit availability, empty/error/review-block semantics for current shells instead of implicit null-only behaviour.
- `Operational side panels`:
  runtime now carries richer lifecycle summary: publish readiness, assignment reach, learner uptake, freshness and stale dependency hints.
- `Operational provenance/confidence slice`:
  current shells now expose review/version/audit/publish/source-derived trust markers without pretending that Hebrew NLP confidence is already active.
- `Remaining pre-Iteration-3 work`:
  minimal pre-Iteration-3 shell hardening is now closed; next UX expansion can move toward institutional surfaces and later Hebrew-premium depth without re-opening shell honesty gaps.

## Empty / Loading / Error / Review States Matrix
| Surface Type | Empty State Requirement | Loading State Requirement | Error State Requirement | Review/Governance Requirement |
|---|---|---|---|---|
| Student reading | Понятный next action, а не “ничего нет” | Loading сохраняет context и directionality | Ошибка не должна выглядеть как потеря прогресса | If package unavailable, cause should be explicit (`not published`, `missing`, `review blocked`) |
| Teacher authoring | Empty library/import states должны вести к первому meaningful action | Long-running preparation/loading должна быть structured | Failure states должны сохранять authored context | Publish blockers must be explicit and tied to review/version/glossary state |
| Reviewer workspace | Empty inbox = operational signal, не dead screen | Queue refresh and diff loading must preserve selection context | Errors должны быть audit-friendly | Decision consequences must be visible before action |
| Course/admin | Empty states должны объяснять missing objects/scopes | Loading не должен скрывать structural context | Error states должны быть actionable | Governance state нельзя терять при admin actions |

## Phase-by-Phase Delivery

### Current Phase
- UX architecture
- workspace contracts
- object-centric navigation model
- Hebrew-first interaction rules
- execution control integration
- UI/API alignment framing
- readiness-gate driven UI delivery planning (vertical slices instead of big-bang frontend)
- pilot implementation layer now begins with fixed scope and frontend model, and must continue through screen specs plus role flows before active UI buildout
- first production Student Reading Workspace slice on the current FastAPI shell
- teacher and reviewer shells with runtime-backed operational side panels
- runtime-backed surface honesty semantics and first provenance/confidence trust slice
- shared continuity and trust partials now keep student/teacher/reviewer shells on one operational contract
- deterministic manual QA fixtures as part of current workspace delivery evidence

### Next Phase
- P0 workspace implementation surfaces:
- deepen course/admin/library surfaces as the next institutional stratum
- deepen retrieval/search-safe object navigation and evidence-friendly context
- expand evaluation-linked trust cues without pretending that Hebrew runtime confidence is already active

### Vertical Slice Rule
- UI implementation идёт не “после всего backend” и не “сразу для всех ролей”, а по surface readiness-gates.
- Первый production slice: Student Reading Workspace уже реализован поверх verified runtime contracts.
- Второй production slice: Teacher Authoring Workspace уже реализован поверх verified authoring contracts.
- Третий production slice: Reviewer/Governance Workspace уже реализован поверх verified governance contracts.
- Cross-role lifecycle visibility уже stitched across student/teacher/reviewer contours.
- Следующий шаг: richer shell depth и provenance/confidence surfaces без backend-only drift.
- Следующий implementation-layer step: convert pilot surfaces into screen-by-screen specs and role-task flows before high-volume UI coding.

### Readiness Gates for Surface Implementation
| Gate | Requirement |
|---|---|
| 1 | Workspace contract documented |
| 2 | Required payload fields available on runtime boundary |
| 3 | Empty/loading/error/review semantics documented |
| 4 | Critical-path behaviour verified (`tested`/`runtime_verified`) |
| 5 | Migration/perf baseline stable for affected workflows |

### Later Phases
- expanded learning/course/admin surfaces
- technical Hebrew tools
- confidence/provenance rich panels
- Hebrew-premium differentiators after service/runtime maturity

## Acceptance Matrix
| UX Block | `doc_only` | `code_present` | `tested` | `runtime_verified` |
|---|---|---|---|---|
| Workspace inventory and screen map | Canonical surfaces documented | Surface-specific payloads/routes exist | Route/service tests cover intended object flow | Surface behaviour confirmed on running app or future UI shell |
| Role-based workspace contracts | Role contracts documented | API/service guards support role logic | Negative/positive tests on role mismatch and access | End-to-end role flow verified |
| Object-centric navigation model | Flow documented | Deep-linkable payload/object surfaces exist | Behavioural tests cover object-path continuity | Navigation confirmed in runtime surface |
| Hebrew-first interaction rules | Rules documented | Payloads preserve needed data | Regression/behavioural tests cover RTL/nikud/ambiguity data integrity | Real rendered surface verified |
| Premium workspace contracts | Contract documented | API/service behaviour supports contract | Behavioural tests cover happy and non-happy paths | Running workflow confirms deterministic experience |

## Blind Spots / Risks
- **Backend-first drift**
  Runnable shell может вытеснить workspace delivery из execution logic.
- **Frontend-later trap**
  Если interaction rules и contracts не оформить сейчас, будущий UI станет disconnected.
- **One-size-fits-all surface risk**
  High risk для teacher/reviewer/admin if roles collapse into generic CRUD UI.
- **Hebrew-first under-specification**
  Без explicit interaction rules RTL/nikud/ambiguity всплывут слишком поздно.
- **Review/governance hidden from UX**
  Если version/review/provenance останутся backend-only, premium trust не состоится.
- **Visual-polish drift**
  Нельзя подменять workspace architecture декоративным frontend thinking.
- **Operational-trust confusion**
  Нельзя выдавать current reviewed/publishable/stale markers за future Hebrew NLP confidence layer.

## Usage Reminder
- Этот документ должен обновляться каждый раз, когда меняются workspace contracts, navigation model или Hebrew-first interaction rules.
- Execution status управляется через `docs/EPIC_PATCH_REGISTER.md`.
- При изменении baseline должны синхронизироваться `README.md`, `docs/GAP_ANALYSIS.md` и `docs/ARCHITECTURE.md`.
