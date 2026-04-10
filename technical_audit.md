# Technical Audit Report

**Sources**
- `E:\projects\NLP-stack\Подготовка\2. implementation_pack.md`
- `E:\projects\NLP-stack\Подготовка\3. implementation_pack_v2.md`

## 1. Domain Model Assessment

### 1.1 Aggregate Roots (оценка полноты)
Implementation pack (v1) фиксирует 7 aggregate roots (Course, Module, Lesson, ContentPackage, Assignment, GlossaryScope, ReviewBundle) с полями, но **без типов**. В v2 эти агрегаты в целом отражены в SQL (course/module/lesson/content_package/assignment/glossary_scope/review_bundle), что делает модель реализуемой, но требует:
- типизации полей на уровне Domain Entities/DTO как минимум по SQL schema;
- явной фиксации nullable/unique/enum ограничений (в v1 это описано текстом, но не типами/constraints).

**Конкретные расхождения v1↔v2 (domain vs SQL):**
- `ExplanationNote` (v1 entity) отсутствует как таблица `CREATE TABLE` в v2 SQL schemas: нет `explanation_note`/аналогичной таблицы.
- `Version` (v1 entity) в v2 представлена таблицей `artifact_version` (терминологическое расхождение, требует явного маппинга “Version ↔ artifact_version”).
- Название организации: в v1 встречается `org`, в v2 таблица называется `organization` (американская орфография); это критично для единообразия DTO/кода/доков.

### 1.2 Entities (оценка полноты)
В v1 перечислены 13 сущностей, часть из них напрямую ложится на v2 SQL:
- `SourceDocument` → `source_document` (есть).
- `DocumentSegment` → `document_segment` (есть).
- `TextUnit` → `text_unit` (есть).
- `Token/Lemma/WordFormAnalysis/DiacritizedForm/AmbiguityFlag` → `token`, `lemma`, `word_form_analysis`, `diacritized_form`, `ambiguity_flag` (все есть).
- `GlossaryScope/GlossaryEntry/PhraseBankEntry/TermCandidate` → `glossary_scope`, `glossary_entry`, `phrase_bank_entry`, `term_candidate` (все есть).
- `ExerciseSet/ExerciseItem` → `exercise_set`, `exercise_item` (есть).
- `ReviewDecision` → `review_decision` (есть; вместе с `review_bundle`, `review_comment`).

**Покрытие неполное/непрозрачное:**
- В v1 “LearningState” и “SRSCard” описаны как entities; в v2 SQL это раскрыто как `learning_state`, `learning_event`, `srs_card` (ok), но в v1 не закреплены ограничения (например, уникальность по learner+package, idempotency событий).
- В v1 “Assignment safety policy” требует snapshot версии пакета; в v2 это должно быть явно отражено в ссылках (`assignment.published_version_id` или эквивалент). В v2 SQL это есть как `published_version_id` (см. `assignment`), но v1 не фиксирует тип/nullable.

### 1.3 Policies (описание всех 4 политик)
Политики из v1 (как доменные правила) зафиксированы конкретно:
1. Publish policy: publish запрещён если review_state != approved; упражнение нельзя публиковать без утверждённого answer key; low-confidence OCR нельзя показывать без correction flag.
2. Glossary precedence: lesson > course > org/global > personal fallback; при конфликте показать provenance + selected scope.
3. Ambiguity policy: ниже порога confidence UI показывает “не уверено”; ambiguous token не должен silently auto-approve glossary generation.
4. Assignment safety: publish требует snapshot package version; версия immutable post-publish; правки создают новый version.

**Аудит пригодности:** политики описаны как требования, но в v2 SQL constraints они не формализованы автоматически; потребуется “enforcement in services + tests + (частично) CHECK constraints”.

## 2. SQL Schema Assessment

### 2.1 Coverage (сколько таблиц покрыто)
v2 содержит 10 “миграций” как raw SQL внутри документа и покрывает следующие домены:
- Auth/Security: `organization`, `user_account`, `role`, `user_role`
- Courses/Cohorts: `course`, `module`, `lesson`, `cohort`, `cohort_member`
- Documents/Packages: `source_document`, `document_segment`, `content_package`, `text_unit`
- Hebrew NLP: `lemma`, `token`, `word_form_analysis`, `diacritized_form`, `ambiguity_flag`
- Glossary: `glossary_scope`, `glossary_entry`, `phrase_bank_entry`, `term_candidate`
- Exercises/Review: `exercise_set`, `exercise_item`, `review_bundle`, `review_comment`, `review_decision`, `artifact_version`, `audit_event`
- Assignments: `assignment`, `submission`
- Learning state: `learning_state`, `learning_event`, `srs_card`
- Search/Traces: `search_index_job`, `retrieval_trace`
- Eval/Provider logs: `evaluation_run`, `provider_invocation_log`

**Критичный пробел относительно v1 domain entities:** отсутствует таблица для `ExplanationNote`.

### 2.2 FK Integrity (все ли FK корректны)
В v2 FK в целом связаны вокруг `user_account` и core объектов:
- множество `created_by/author_user_id/owner_user_id` ссылаются на `user_account(user_id)` с `RESTRICT/SET NULL/CASCADE` в зависимости от контекста.
- core связи `module.course_id`, `lesson.module_id`, `cohort.course_id`, `cohort_member.cohort_id` определены.

**Риск (конкретный):** без ORM relationships и без unit-of-work транзакционных границ эти FK не гарантируют корректный “workflow state machine”; enforcement будет в сервисах.

### 2.3 Index Coverage (все ли индексы на месте)
В v2 присутствуют `CREATE INDEX` (по тексту schema), но:
- покрытие индексов для частых запросов student/teacher/reviewer workflow не подтверждено отдельной матрицей “query → index”;
- требуется отдельный список “hot paths” (reading workspace, review inbox, glossary resolve/search, retrieval traces) и проверка индексации под них.

## 3. DTO Layer Assessment

### 3.1 Completeness table
В v2 DTO присутствуют в `app/dto/*.py` как классы Pydantic v2 и покрывают:
- Content: `SourceDocumentDTO`, `DocumentSegmentDTO`, `ContentPackageDTO`, `TextUnitDTO`, `ContentPackageSnapshotDTO`
- NLP: `TokenDTO`, `LemmaDTO`, `WordFormAnalysisDTO`, `DiacritizedFormDTO`, `AmbiguityFlagDTO`, `HebrewAnalysisResultDTO`
- Glossary: `GlossaryScopeDTO`, `GlossaryEntryDTO`, `TermCandidateDTO`, `PhraseBankEntryDTO`, `ResolvedGlossaryDTO`
- Review: `ReviewBundleDTO`, `ReviewCommentDTO`, `ReviewDecisionPayloadDTO`, `VersionDTO`, `DiffResultDTO`
- Learning: `LearningStateDTO`, `LearningEventDTO`, `SRSCardDTO`, `NextActionDTO`
- Assignments: `AssignmentDTO`, `SubmissionDTO`, `GradingResultDTO`
- Common: `ActorDTO`, `PaginationDTO` и enum-коды (роль/статусы)

**Пробел:** таблицы security (`organization`, `user_account`, `role`, `user_role`) не имеют явных DTO в v2 (в `common.py` есть коды и actor, но не модели организаций/пользователей).

### 3.2 Consistency с SQL schema
v2 DTO в целом именуются 1:1 с SQL сущностями (content/nlp/glossary/review/learning/assignments). На уровне types в DTO присутствуют:
- явные `Optional[...]` для nullable;
- списки и вложенные структуры (`ContentPackageSnapshotDTO`, `HebrewAnalysisResultDTO`, `ResolvedGlossaryDTO`).

**Проблема:** v1 domain model не типизирован; единственный строгий источник типов в пакете сейчас фактически v2 SQL/DTO.

## 4. Contract Layer Assessment

### 4.1 Protocol completeness
В v2 явно определены Protocol contracts:
- `DocumentPipelineContract` (materialize_content_package)
- `HebrewNlpCoreContract` (analyze_text_unit, analyze_token)
- `BilingualMediationContract` (в тексте присутствует блок, но полнота методов не подтверждена в “списке 8 контрактов” из требований v1)
- `GlossaryContract` (extract_candidates/create_entry/approve_entry/resolve_for_package/search_entries)
- `ReviewContract` (create_review_bundle/assign_bundle/submit_decision/get_diff)
- `SearchContract` (search)
- `AssignmentContract` (publish_assignment)

**Missing относительно списка контрактов в v1/v2 спецификации (ожидаемые, но не представлены как Protocol в v2 тексте):**
- `LearningStateContract`
- `ExerciseContract`
- `AiProviderRouterContract`

### 4.2 Request/Response coverage
Request/response модели для контрактов в v2 присутствуют (в виде `BaseModel` request классов рядом с Protocol), но coverage “все методы из blueprint” не подтверждена для missing контрактов выше.

## 5. Services Assessment

### 5.1 Skeleton vs stub vs partial
В v2 присутствуют “skeleton service interfaces” для:
- `content_package_service.py`
- `glossary_service.py`
- `review_service.py`
- `assignment_service.py`
- `search_service.py`

По тексту видно, что это **partial implementations** (есть реальные участки логики и model_validate), но слой dependency wiring (UoW, repositories, config) в v2 не описан как готовый runtime.

### 5.2 Dependencies
Сервисы в v2 по смыслу зависят от:
- DB repositories / UoW (`infra/db/repositories/*`, `infra/db/unit_of_work.py`)
- DTO/contracts (`app/dto/*`, `app/contracts/*`)
- (для search) retrieval/rerank и trace storage

**Пробел:** документный pipeline, hebrew NLP core, bilingual mediation и provider router не представлены как runtime services (только contracts/упоминания).

## 6. Iteration 1 Slice Assessment

### 6.1 Realistic scope?
Iteration 1 slice в v1 структурно задан (P0-epics и задачи), но реалистичность зависит от отсутствующих runtime слоёв:
- нет приложения (FastAPI app factory, DI container, config) в пакете v2 как реализованных файлов;
- нет ORM relationships/repositories в виде конкретных артефактов (в v2 это указано как директории/обязанности).

### 6.2 Dependencies identified?
Зависимости P0 сценариев в v1 (“базовые инфраструктурные сценарии”) обозначены, но не превращены в “build order” с quality gates. Для Iteration 1 потребуются: миграции + UoW + репозитории + базовые сервисы + smoke flow + минимальные gates (OCR order, morphology confidence, glossary precedence, review gate).

## 7. Consistency Matrix
Статусы:
- `complete`: SQL + DTO + Contract + Service явно присутствуют в v2 как артефакт/описание
- `partial`: присутствуют частично (например, SQL+DTO есть, но contract/service отсутствуют или только как упоминание)
- `stub`: есть только заголовок/placeholder (в рамках v2 документа встречается редко)
- `missing`: отсутствует в v2 артефактах/описаниях

| SQL Table | ORM Model | DTO | Contract Method | Service | Статус |
|---|---|---|---|---|---|
| organization | `infra/db/models/*` | — | — | — | partial |
| user_account | `infra/db/models/*` | — | — | — | partial |
| role | `infra/db/models/*` | — | — | — | partial |
| user_role | `infra/db/models/*` | — | — | — | partial |
| course | `infra/db/models/*` | — | — | — | partial |
| module | `infra/db/models/*` | — | — | — | partial |
| lesson | `infra/db/models/*` | — | — | — | partial |
| cohort | `infra/db/models/*` | — | — | — | partial |
| cohort_member | `infra/db/models/*` | — | — | — | partial |
| source_document | `infra/db/models/*` | `SourceDocumentDTO` (`app/dto/content.py`) | `DocumentPipelineContract.materialize_content_package` | `content_package_service.py` | partial |
| document_segment | `infra/db/models/*` | `DocumentSegmentDTO` (`app/dto/content.py`) | `DocumentPipelineContract.materialize_content_package` | `content_package_service.py` | partial |
| content_package | `infra/db/models/*` | `ContentPackageDTO` (`app/dto/content.py`) | `DocumentPipelineContract.materialize_content_package` | `content_package_service.py` | complete |
| text_unit | `infra/db/models/*` | `TextUnitDTO` (`app/dto/content.py`) | `HebrewNlpCoreContract.analyze_text_unit` | `content_package_service.py` | partial |
| lemma | `infra/db/models/*` | `LemmaDTO` (`app/dto/nlp.py`) | `HebrewNlpCoreContract.*` | — | partial |
| token | `infra/db/models/*` | `TokenDTO` (`app/dto/nlp.py`) | `HebrewNlpCoreContract.*` | — | partial |
| word_form_analysis | `infra/db/models/*` | `WordFormAnalysisDTO` (`app/dto/nlp.py`) | `HebrewNlpCoreContract.*` | — | partial |
| diacritized_form | `infra/db/models/*` | `DiacritizedFormDTO` (`app/dto/nlp.py`) | `HebrewNlpCoreContract.*` | — | partial |
| ambiguity_flag | `infra/db/models/*` | `AmbiguityFlagDTO` (`app/dto/nlp.py`) | `HebrewNlpCoreContract.*` | — | partial |
| glossary_scope | `infra/db/models/*` | `GlossaryScopeDTO` (`app/dto/glossary.py`) | `GlossaryContract.*` | `glossary_service.py` | complete |
| glossary_entry | `infra/db/models/*` | `GlossaryEntryDTO` (`app/dto/glossary.py`) | `GlossaryContract.*` | `glossary_service.py` | complete |
| phrase_bank_entry | `infra/db/models/*` | `PhraseBankEntryDTO` (`app/dto/glossary.py`) | `GlossaryContract.resolve_for_package` | `glossary_service.py` | partial |
| term_candidate | `infra/db/models/*` | `TermCandidateDTO` (`app/dto/glossary.py`) | `GlossaryContract.extract_candidates` | `glossary_service.py` | complete |
| exercise_set | `infra/db/models/*` | — | — (`ExerciseContract` missing) | — | missing |
| exercise_item | `infra/db/models/*` | — | — (`ExerciseContract` missing) | — | missing |
| review_bundle | `infra/db/models/*` | `ReviewBundleDTO` (`app/dto/review.py`) | `ReviewContract.*` | `review_service.py` | complete |
| review_comment | `infra/db/models/*` | `ReviewCommentDTO` (`app/dto/review.py`) | `ReviewContract.*` | `review_service.py` | partial |
| review_decision | `infra/db/models/*` | `ReviewDecisionPayloadDTO` (`app/dto/review.py`) | `ReviewContract.submit_decision` | `review_service.py` | partial |
| artifact_version | `infra/db/models/*` | `VersionDTO` (`app/dto/review.py`) | `ReviewContract.get_diff` | `review_service.py` | partial |
| audit_event | `infra/db/models/*` | — | — | — | missing |
| assignment | `infra/db/models/*` | `AssignmentDTO` (`app/dto/assignments.py`) | `AssignmentContract.publish_assignment` | `assignment_service.py` | complete |
| submission | `infra/db/models/*` | `SubmissionDTO` (`app/dto/assignments.py`) | `AssignmentContract.publish_assignment` | `assignment_service.py` | partial |
| learning_state | `infra/db/models/*` | `LearningStateDTO` (`app/dto/learning.py`) | — (`LearningStateContract` missing) | — | missing |
| learning_event | `infra/db/models/*` | `LearningEventDTO` (`app/dto/learning.py`) | — (`LearningStateContract` missing) | — | missing |
| srs_card | `infra/db/models/*` | `SRSCardDTO` (`app/dto/learning.py`) | — (`LearningStateContract` missing) | — | missing |
| search_index_job | `infra/db/models/*` | — | — | — | missing |
| retrieval_trace | `infra/db/models/*` | — | `SearchContract.search` (trace_id в ответе) | `search_service.py` | partial |
| evaluation_run | `infra/db/models/*` | — | — | — | missing |
| provider_invocation_log | `infra/db/models/*` | — | — (`AiProviderRouterContract` missing) | — | missing |

