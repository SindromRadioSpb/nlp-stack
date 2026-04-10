# Context Synthesis — Hebrew-first EdTech Platform

## 1. Product Thesis
Hebrew-first EdTech workstation для русскоязычных студентов и ивритоязычных преподавателей: ядро не “AI tutor”, а 3 контура (Student Learning + Teacher/Content Ops + Review/Governance) поверх document pipeline, Hebrew NLP core (морфология/никуд/омография), glossary-aware билингвальной медиaции и quality gates, с ориентацией на local Hebrew anchor + cloud escalation.

## 2. Role Model Matrix
| Роль | JTBD | P0 сценарии | UI stratum | Цена ошибки |
|---|---|---|---|---|
| 1. Русскоязычный студент с нуля | Пройти от 0 к базовому чтению/пониманию/общению; сформировать привычку занятий | S‑A1, S‑A2, S‑G1 | Wizard-first, крупная Hebrew-типографика, минимальный шум, предсказуемая прогрессия | “Я ничего не понимаю — бросаю” (ложно отрицательный сигнал) |
| 2. Beginner/intermediate студент | Стабильно читать/понимать тексты уровня; укреплять морфологию/словарь; практиковать навыки | S‑A1, S‑A2, S‑G1 | Reading workspace + drills + SRS, быстрые объяснения | Закрепление ошибок из-за неверных авто-объяснений грамматики |
| 3. Продвинутый студент | Работать с “живыми” документами без огласовок; расширять лексику и стиль | S‑A2, S‑D1, S‑D2 | Expert mode, richer panels, меньше подсказок, больше контроля | Ошибки терминологии/стиля в академическом/проф. контексте |
| 4. Technical/professional студент | Осваивать специализированный иврит (тех/юрид/мед); точность терминов | S‑D2, S‑E1, S‑H1 | Technical vertical tools, glossary-first, traceability | Неправильный термин/интерпретация с юр./инженерными последствиями |
| 5. Ивритоязычный преподаватель | Быстро готовить и адаптировать материалы, задавать/проверять задания, вести группу | S‑B1, S‑B2, S‑G2, S‑H1 | Teacher workspace: очереди задач, authoring studio, publish | Неверные подсказки/оценки подрывают авторитет преподавателя |
| 6. Ивритоязычный преподаватель для русскоязычных | Билингвальные объяснения/упражнения, терминология | S‑B1, S‑B2, S‑D2 | Split-view (he+ru), редактор объяснений, glossary scopes | n/a |
| 7. Методист/автор | Курсы/уроки/банк упражнений, стандарты | S‑C1, S‑B1, S‑F1 | Course/Lesson builder, templates, governance hooks | n/a |
| 8. Редактор/reviewer/QC | QA перевода/морфологии/никуд/OCR, approval gates | S‑F1, S‑E1 | Review inbox, compare versions, audit trail | n/a |
| 9. Куратор/администратор | Курсы/группы/роли, прогресс/нагрузка | S‑H1, S‑C1 | Admin console, отчёты/фильтры, policy/config | n/a |
| 10. Лингвист/NLP-оператор | NLP пайплайны, корпуса, конфиги | S‑D1, S‑D2, S‑E1 | Expert: настройки морфологии/pipeline, quality reports | n/a |

## 3. Scenario Taxonomy
| Категория | Описание | Примеры P0 | Примеры P1 |
|---|---|---|---|
| A. Учебные сценарии студента | Чтение, словарь, грамматика, аудирование/говорение/письмо, карточки | S‑A1, S‑A2 | S‑A3, S‑A4 |
| B. Сценарии преподавателя | Создание/адаптация материалов, задания, тесты | S‑B1, S‑B2 | S‑B3 |
| C. Методические сценарии | Курсы/уроки, банк упражнений, QA методики | S‑C1 | n/a |
| D. NLP/AI‑assisted workflows | Морфология, диакритизация, перевод, генерация упражнений | S‑D1, S‑D2 | n/a |
| E. Контент и документы | Импорт, OCR, разбор PDF, сборка учебных пакетов | S‑E1 | n/a |
| F. Качество, доверие и контроль | Approval, версии, audit trail, safety | S‑F1 | n/a |
| G. UX/Workspace | Onboarding, workspaces, multi‑panel, RTL/LTR | S‑G1, S‑G2 | n/a |
| H. Административные | Курсы, роли, библиотеки, аналитика, AI/NLP конфиг | S‑H1 | n/a |

## 4. Top Critical Scenarios (P0/P1)
| ID | Название | Роль | Приоритет | Зависимость |
|---|---|---|---|---|
| S‑A1 | Guided чтение адаптированного текста с морфологическим разбором и никуд | 1–3 | P0 | S‑E1, S‑G1, S‑D1 |
| S‑A2 | Словарь+SRS по текущему курсу (cards/SRS) | 1–4 | P0 | n/a |
| S‑A3 | Аудирование с TTS/STT и разбором ошибок произношения | 1–3 | P1 | n/a |
| S‑A4 | Письмо с автоматическим разбором ошибок (морфология/лексика) | 2–4 | P1 | n/a |
| S‑B1 | Создание учебного пакета из ивритского текста (текст+глоссарий+упражнения) | 5–7 | P0 | S‑E1, S‑D1, S‑D2, S‑F1, S‑G2 |
| S‑B2 | Адаптация оригинального текста под уровень группы | 5–7 | P0 | n/a |
| S‑B3 | Создание и проверка тестов и контрольных | 5–7 | P1 | n/a |
| S‑C1 | Курсовой конструктор (learning paths, уровни, модули) | 7, 9 | P0 | n/a |
| S‑D1 | Морфологический разбор и диакритизация как сервис для всех сценариев | 1–8, 10 | P0 | n/a |
| S‑D2 | he↔ru translation+glossary‑aware генерация | 1–8, 10 | P0 | n/a |
| S‑E1 | Импорт PDF/скана и превращение в учебный пакет | 5–8, 10 | P0 | n/a |
| S‑F1 | Reviewer approval + versioning + audit trail | 7–9 | P0 | n/a |
| S‑G1 | Student onboarding с диагностикой уровня | 1–4 | P0 | n/a |
| S‑G2 | Teacher workspace с очередями задач и материалами | 5–7 | P0 | n/a |
| S‑H1 | Управление курсами, группами и ролями | 9 | P0 | n/a |

## 5. IA Map Summary
### Student Space
Home; Continue Learning; Reading; Practice; Writing; Speaking/Listening; Glossary; Review/SRS; Assignments; Progress.

### Teacher Space
Dashboard; Course Workspace; Lesson Builder; Content Import; Adaptation Studio; Glossary/Termbase; Exercise Builder; Assessment Builder; Assignment Publish; Analytics.

### Reviewer Space
Review Inbox; Linguistic QA; Translation QA; OCR/Parse QA; Version Compare; Approval Queue; Audit Trail.

### Content Library
Documents; Lesson Packages; Templates; Glossaries; Phrase Banks; Media; Shared Resources; Project Resources.

### Admin
Courses & Cohorts; Roles & Permissions; Resource Scopes; AI/NLP Configuration; Usage/Cost/Quotas; Logs/Monitoring; Data/Privacy Policies.

### Shared
Search; Command Palette; Notifications; Context Panel; Help/Explainability; Activity/History.

## 6. P0/P1 Module Map
| Module | P0/P1 | Сценарии |
|---|---:|---|
| Identity & Role Mode | P0 | S01, S30, S33 |
| Content Object Model | P0 | S02, S12, S16, S24 |
| Hebrew NLP Core | P0 | S03, S14, S39 |
| Document Ingestion Pipeline | P0 | S12, S37, S38 |
| Bilingual Reading Workspace | P0 | S02, S05, S06 |
| Glossary / Termbase Engine | P0 | S05, S15, S25 |
| Teacher Authoring Studio | P0 | S13, S14, S16 |
| Review / Approval Workflow | P0 | S19, S26, S35 |
| Assignment / Cohort Basics | P0 | S27, S33 |
| Retrieval + Search Core | P0 | S05, S21, S24 |
| Versioning / Audit | P0 | S20, S35 |
| Evaluation / Observability Core | P0 | internal QA, release gates |
| SRS / Review Engine | P1 | S07 |
| Writing Feedback Engine | P1 | S08 |
| Curriculum / Course Designer | P1 | S17, S22, S23 |
| OCR Correction Workflow | P1 | S37 |
| Confidence / Source Trace UI | P1 | S21 |
| Analytics by learner/cohort/content | P1 | S28 |
| TTS / Pronunciation Support | P1 | S04 |
| Assessment Builder | P1 | S10, S18 |
| Technical Hebrew Vertical Tools | P1 | S11 |
| Bulk Ops / Power User Tools | P1 | S31 |

## 7. Service Boundaries
1. Identity/Access — users/roles/permissions/workspace mode resolution.
2. Course & Cohort — courses/modules/lessons/cohorts/assignments/publish targets.
3. Content Package — source documents, structured packages, text units, package state machine.
4. Document Pipeline — import jobs, OCR, layout/reading order, segmentation, parse confidence, table extraction.
5. Hebrew NLP Core — morphology/lemma/diacritics/ambiguity artifacts as a service.
6. Bilingual Mediation — he↔ru translation, simplification, alignment, RU explanations.
7. Glossary/Termbase — glossary scopes, entries, phrase bank, precedence/resolution.
8. Exercise & Assessment — exercise sets/items, assessment templates, grading contracts.
9. Review & Governance — review bundles, comments, decisions, publish gates, audit trail.
10. Learning State/SRS — learning events/state, SRS cards, next actions.
11. Retrieval/Search — indexing, query, rerank, traceability.
12. Speech — TTS/STT/pronunciation support surfaces.
13. Evaluation/Observability — regression/golden sets, metrics, gates, provider logs.
14. AI Provider Router — policy-based routing, quotas/costs, fallbacks.

## 8. Iteration Roadmap (0-5)
**Iteration 0:** role-mode matrix, domain object model v1, content lifecycle, IA low-fi, bidi/RTL ruleset, review/publish model, quality metrics, gold sets.
**Iteration 1:** end-to-end core loop (student + teacher): identity/roles, content package, doc import, Hebrew NLP, bilingual reading, glossary, teacher authoring, review queue, assignment publish basics, retrieval, telemetry basics.
**Iteration 2:** SRS, version compare/rollback, OCR correction, RU explanation editor, confidence/provenance panel, analytics basics, glossary scopes, templates.
**Iteration 3:** curriculum designer, cohort analytics, assessment builder, shared content library, glossary scopes (global/project/course), admin console basics.
**Iteration 4:** technical Hebrew tools, TTS/pronunciation, writing feedback depth, advanced study mode, stronger retrieval/search.
**Iteration 5:** STT speaking practice, enterprise local mode, provider policy router, advanced observability, guarded agentic workflows.

## 9. Architectural Laws
1. Сначала content system, потом AI.
2. Hebrew NLP core — отдельный сервисный слой.
3. Document pipeline — P0, не P2.
4. Review обязателен (human-in-the-loop перед publish).
5. Один экран для всех ролей — ошибка (нужны отдельные режимы и workspaces).

## 10. Hebrew-First Requirements
- RTL/LTR rendering: split views, корректный bidi при смешении Hebrew+Latin, стабильный reading order после OCR.
- Никуд/диакритика: поддержка отображения/масштабирования/выделения; работа с текстами без огласовок как default для “живых” документов.
- Морфология: лемма/биньян/формы/части речи как first-class артефакты UI и данных; устойчивость к префиксально-суффиксальной “упаковке”.
- Омография/неоднозначность: честные confidence-сигналы и workflow на review для low-confidence анализа.
- Морфологическая плотность: нормализация токенизации/сегментации, подсветка морфем, “novice/expert”.
- Документы без огласовок: адаптация под уровень, glossary-aware объяснения на русском, контроль “не искажать смысл”.
