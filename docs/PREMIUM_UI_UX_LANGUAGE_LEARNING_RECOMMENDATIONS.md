# Premium UI/UX Recommendations — Hebrew-first Language Learning Platform

## Purpose
Этот документ фиксирует product/UX recommendations для premium Hebrew-first платформы изучения иврита русскоязычными студентами и работы преподавателей/методистов с учебными материалами.

Документ опирается на:
- `Подготовка/Step_0/scenario_foundation_verbatim.md`
- `Подготовка/Step_0/Предпроектная сценарная проработка Hebrew-first EdTech-приложения (русский ↔ иврит).md`
- `docs/UI_UX_EXECUTION_PLAN.md`
- `docs/ARCHITECTURE.md`

Документ не меняет active runtime perimeter. Это research-backed recommendation layer для следующих product/UX решений.

## Status and Boundary of This Document
Этот документ описывает `recommended` и `proposed` product/UX direction.
Он не является:
- implementation spec;
- patch-plan;
- runtime status document;
- подтверждением того, что рекомендованные surfaces уже реализованы.

Актуальная runtime-truth по уже собранным поверхностям и delivery horizon остаётся в:
- `docs/UI_UX_EXECUTION_PLAN.md`
- `docs/ARCHITECTURE.md`
- `docs/EPIC_PATCH_REGISTER.md`
- `README.md`

Если какой-то surface или workflow описан здесь, но не подтверждён в execution documents, это следует читать как recommendation layer, а не как текущее состояние продукта.

## Executive Summary
- Платформа должна проектироваться не как “AI tutor”, а как Hebrew-first learning and material operations system.
- P0 value создают не экзотические AI-функции, а сильные workspaces: reading, authoring, review, course/admin.
- Premium UX в этом продукте означает: высокий контроль, низкая визуальная энтропия, role-specific depth, explainability, predictable publish/review behaviour и работа с реальными документами, видео и glossary-rich materials.
- Для language learning наибольшую pedagogical ценность дают:
  - retrieval practice и spaced repetition;
  - captioned / interactive video;
  - explicit vocabulary and morphology support;
  - teacher-guided adaptation;
  - visible feedback loops;
  - strong continuity between content, task, review and progress.
- Для Hebrew-first платформы UI/UX обязан учитывать:
  - RTL/LTR mixed-script stability;
  - nikud as pedagogical aid, not decoration;
  - morphology/lemma ambiguity;
  - split-view by default for bilingual workflows;
  - review/provenance signals as first-class UI objects.

## Governing Product Position
Продукт должен позиционироваться как:
- premium Hebrew-first learning workspace;
- bilingual reading and explanation system;
- teacher authoring and adaptation platform;
- governance-aware publication pipeline;
- integration-friendly educational operating layer.

Не стоит позиционировать продукт как:
- “ещё один AI tutor”;
- generic LMS;
- generic flashcard tool;
- generic video player with subtitles.

## Why Premium Value Comes from Role-Based Workspaces, Not AI-Chat-First UX
Для этой платформы premium value возникает не из того, что learner разговаривает с моделью на главном экране, а из того, что каждая роль получает рабочую среду, соответствующую её задаче.

AI-chat-first IA здесь слаба по четырём причинам:
- разрушает object continuity между `LessonPackage`, текстом, glossary, practice и review;
- скрывает review/version/publish governance за однотипным conversational screen;
- плохо поддерживает document/video workflows, где критичны parallel panes и anchored context;
- не даёт достаточно честной опоры для Hebrew morphology, niqqud ambiguity, provenance и source trace.

Отсюда product rule:
- AI должен быть co-pilot слоем внутри workspace;
- workspace, а не чат, должен оставаться primary container of action;
- learner, teacher и reviewer должны видеть разные operational truths, а не общую “умную ленту”.

## Research-Derived Product Principles

### 1. Dual Value Stream, Not Single Learner Flow
Платформа должна обслуживать два равноправных контура:
- learner loop: read -> understand -> analyze -> practice -> review -> repeat
- educator loop: ingest -> adapt -> annotate -> assign -> review -> publish -> reuse

Следствие для UX:
- student and teacher are not different skins of one app;
- authoring and review cannot be hidden behind lightweight settings or forms;
- every student-facing object should have a teacher/reviewer lifecycle behind it.

### 2. Learning Surfaces Must Be Object-Centric
Основной объект платформы не “screen”, а `ContentPackage` и его производные:
- `SourceDocument`
- `ContentPackage`
- `TextUnit`
- `Token`
- `Lemma`
- `GlossaryEntry`
- `ExerciseSet`
- `Assignment`
- `LearningState`
- `ReviewBundle`

Следствие:
- navigation должна вестись через object continuity;
- deep links должны открывать объект в правильном workspace;
- search должен искать не “страницы”, а объекты и их связи.

В product-language допустимо использовать слово “lesson”, но оно не должно подменять package-centric architecture.
Педагогическая единица может называться lesson package, однако source of truth должен оставаться package object со связанными артефактами, а не screen-level lesson page.

### 3. Premium UX = Clarity + Control + Evidence
Premium слой здесь не сводится к визуальному polish.
Он складывается из:
- ясного next action;
- контекстной continuity;
- teacher-visible blockers;
- reviewer-visible consequences;
- student-visible trust/explanation signals;
- минимизации лишнего переключения между модами.

### 4. Hebrew-first Means Cognitive Scaffolding
Иврит для русскоязычного пользователя создаёт специфическую когнитивную нагрузку:
- буквенная система и визуальная непривычность;
- отсутствие/вариативность огласовок;
- morphological packing;
- омография;
- RTL/LTR interference.

Следствие:
- beginner UX должен давать progressively reducible scaffolding;
- advanced UX должен давать depth without clutter;
- one-mode-for-all is structurally wrong.

## Lesson Package as Canonical Learning Object
Премиальная Hebrew-first платформа должна относиться к `LessonPackage` как к canonical learning object.

Минимальный состав lesson package:
- source asset;
- aligned Hebrew text;
- Russian explanation layer;
- glossary;
- morphology cards;
- exercises;
- media;
- teacher notes;
- version history;
- usage analytics.

Практическое следствие:
- текст, видео, practice, review и analytics не должны существовать как несвязанные islands;
- external integrations могут расширять package, но не должны заменять его;
- если внешний объект нельзя привязать к `LessonPackage`, он остаётся extension surface, а не canonical content truth.

## Role-Specific UX Recommendations

## Student Workspace

### Three-Pane Student Workspace Model
Student Workspace стоит проектировать как трёхпанельную learning environment:
- Primary pane: Hebrew content / video / audio / document
- Linguistic pane: lemma / morphology / niqqud / pronunciation / glossary / examples
- Action pane: tasks / notes / review / mini-check / next step

Смысл этой модели в том, что learner не выталкивается из основного контента каждый раз, когда хочет понять форму, посмотреть перевод, сделать mini-check или вернуться к next action.

Anti-pattern:
- отдельная страница “словарь”;
- отдельная страница “упражнения”;
- отдельная страница “повторение”;
- отдельная страница “чат”.

Такая фрагментация разрушает continuity и делает Hebrew-first learning тяжелее, а не легче.

### Student Home
Должно быть видно сразу:
- continue learning
- due SRS / review items
- current package
- weak spots
- course/assignment urgency
- recent feedback

Чего не должно быть:
- teacher/admin clutter
- giant dashboard with unrelated widgets
- vague motivational cards without operational value

### Reading Workspace
Это главный premium surface платформы.

Обязательные блоки:
- Hebrew/RU split-view
- ordered `TextUnit` rail
- progress marker
- next meaningful action
- morphology/lemma drilldown
- glossary strip
- note/annotation toggle
- provenance/confidence micro-panel
- review/publication state visibility where relevant

Рекомендации:
- default mode for beginners: cleaner, larger typography, fewer simultaneous panels
- expert mode: denser side panels, hotkeys, persistent analysis context
- Hebrew text should be stable under mixed numbers, Latin snippets and punctuation
- clicking a token should not eject the learner into another screen; analysis should be inline or side-panel based
- student should always understand whether a package is:
  - available
  - not published
  - review blocked
  - stale
  - partially adapted

### Guided Reading as Flagship Surface
Guided reading должен быть главным premium surface платформы.

Это не просто e-reader и не “текст плюс attached chat”.
Это environment, в котором learner:
- читает содержательно;
- получает staged linguistic support;
- видит next action;
- может перейти в practice без потери контекста;
- понимает, насколько материал reviewed, publishable и fresh.

Если guided reading слаб, остальные modality layers не компенсируют главный продуктовый дефицит.

### SRS / Practice
SRS должен быть отдельной learning surface, но не disconnected from reading.

Правильная модель:
- reading creates vocabulary/events/context
- SRS brings learner back to high-value items
- next recommended action links reading and SRS

Неправильная модель:
- isolated flashcard island with no content provenance

### Video-Based Learning
Video в language learning должен реализовываться как learning object, а не просто embed.

P0 expectations:
- caption support
- transcript panel
- segment-level note anchors
- vocabulary extraction from transcript
- click-to-freeze sentence or fragment
- send fragment to glossary / exercise builder

P1 expectations:
- interactive checkpoints
- comprehension prompts
- pronunciation shadowing
- segment replay shortcuts
- assignment linkage

Важно:
- subtitles/captions should be configurable:
  - Hebrew captions
  - Russian explanation layer
  - teacher-authored annotations
- dual subtitles should not be always-on by default; they must be staged by level and task type

### Video Learning Workspace as Pedagogical Object
Видео должно трактоваться как pedagogical object с собственной структурой:
- transcript provenance;
- segment boundaries;
- teacher annotations;
- glossary extraction path;
- reviewability;
- assignment linkage;
- learner continuity with reading and practice.

Bare video embed недостаточен даже для free-first стратегии.
Педагогическая ценность возникает тогда, когда видео становится lesson-package-aware объектом, а не внешним окном внутри курса.

## Teacher Workspace

### Five-Step Teacher Authoring Studio Model
Teacher Workspace стоит проектировать как five-step studio:
1. Import
2. Adapt
3. Explain
4. Package
5. Review / Publish

Коротко по шагам:
- Import: ingestion исходного текста, документа, transcript или media asset;
- Adapt: упрощение, сегментация, bilingual mediation, level-specific shaping;
- Explain: glossary, morphology notes, RU explanation layer, task hints;
- Package: сборка teacher-facing lesson package с media, exercises, notes и assignment intent;
- Review / Publish: version check, blockers, reviewer handoff, publish authority.

Такой studio model не должен схлопываться в generic form editor.
Teacher должен видеть, на каком именно шаге находится пакет и какие artefacts/constraints мешают publishability.

### Teacher Home
Teacher home должен быть operational hub, а не static dashboard.

На первом экране:
- packages in draft / in review / ready / blocked
- glossary readiness issues
- assignment readiness
- recent learner uptake
- review requests
- import queue

### Authoring Workspace
Teacher authoring должен работать как studio.

Минимальная panel architecture:
- source / imported content
- package structure
- adaptation pane
- glossary pane
- task/exercise pane
- blockers and readiness pane
- version/review context

Premium patterns:
- side-by-side original and adapted text
- batch operations on glossary candidates
- save reusable authoring patterns/templates
- quick lesson variants by level or cohort
- visible publish blockers tied to exact object state

### Lesson and Material Development
Материалы должны проектироваться как composable packages:
- text
- video
- vocabulary block
- grammar focus
- discussion prompt
- writing task
- review task
- assignment

Правильная teacher UX:
- create from document
- create from video/transcript
- create from glossary set
- remix existing package
- clone by level
- assign to cohort with visible prerequisites

## Reviewer / Governance Workspace

Reviewer UX должен быть built for decision quality.

Обязательные блоки:
- inbox with severity and status
- version lineage
- source vs adapted compare
- glossary and terminology diff
- trust blockers
- decision consequence preview
- audit tail

Ключевой принцип:
- reviewer surface should expose enough context to approve or reject confidently without opening ten separate pages

### Reviewer / QA as Mandatory Premium Layer
Reviewer / QA Workspace должен оставаться first-class surface, а не hidden admin appendix.

Его роль:
- approval authority;
- version compare;
- confidence/source trace;
- human-in-the-loop verification;
- enforcement of no-autonomous-publish rule for AI-generated student-facing content.

Premium governance в этой платформе означает, что:
- publishability не определяется только фактом “система смогла сгенерировать материал”;
- reviewer видит version lineage и source trace рядом с decision;
- student-facing quality не может зависеть от невидимых автоматических переходов.

## Course / Admin / Library Surfaces

### Course / Cohort
Для language platform premium-tier course/admin UX должен поддерживать:
- sequencing of packages by level and skill
- cohort-specific variants
- assignment visibility
- learner uptake snapshots
- teacher workload visibility

### Shared Library
Shared library должна быть не file dump, а curation surface:
- filter by level, skill, domain, status, source, teacher, review state
- search by object and linguistic artifact
- reuse and clone
- provenance visible before import into course flow

## Core UX Patterns That Should Be Built In

### 1. Split-View Everywhere It Matters
Использовать split-view как core pattern для:
- Hebrew/Russian
- source/adapted
- version A/version B
- video/transcript
- learner view / teacher context preview

### 2. Progressive Disclosure
Новичок и эксперт должны работать с одними объектами, но на разной depth.

Beginner mode:
- fewer panels
- more guidance
- larger type
- explicit scaffolding

Expert mode:
- denser information
- hotkeys
- panel persistence
- batch operations

### 3. Inline, Side-Panel, Not Modal Chaos
Language analysis, glossary edits, provenance and comments should prefer:
- inline expansion
- anchored side panels
- contextual drawers

Нужно избегать:
- modal-over-modal UI
- hard navigation breaks for every micro-action

### 4. Honest State Design
Каждый surface должен иметь professional-grade:
- empty state
- loading state
- blocked state
- stale state
- error state
- review-required state

Для учебной платформы это не polish, а trust contract.

### 5. Context Preservation
Пользователь не должен терять:
- where they were in the text/video
- selected token/term
- current package
- cohort context
- current review decision frame

### 6. Continuity Between Media, Text, Glossary, Practice and Review
Premium UX должен сохранять continuity между media, text, glossary, practice и review как внутри одного package, так и между ролями.

Неправильно:
- video отдельно;
- reading отдельно;
- glossary отдельно;
- review отдельно;
- teacher logic отдельно от learner reality.

Правильно:
- один package связывает modality layers;
- practice и SRS понимают, из какого контента возник item;
- review видит pedagogical consequences of publish decision;
- teacher видит, что learner actually encountered and repeated.

### 7. AI as Co-Pilot, Not Main Screen
AI здесь должен помогать:
- адаптировать;
- объяснять;
- подсвечивать blockers;
- предлагать variants;
- помогать teacher/reviewer workflow.

AI не должен:
- становиться основной IA;
- подменять source trace;
- обходить review gate;
- создавать illusion of pedagogical certainty там, где нужна human judgement.

## Pedagogical Recommendations for Premium Learning Effectiveness

### 1. Build Around Retrieval, Not Exposure Alone
Видео, тексты и объяснения полезны, но retention растёт, когда learner repeatedly retrieves.

Следствие:
- every meaningful reading/video experience should be convertible into review objects
- teacher should be able to promote vocabulary/items into practice loops
- platform should surface why an item is due

### 2. Use Captions Strategically
Research on captioned video consistently supports benefits for listening comprehension and vocabulary learning, but captions should be task-aware rather than permanently overloaded.

Практически:
- beginners: more guided caption support
- intermediate: target-language captions by default, native-language help on demand
- advanced: selective support, replay and transcript tools, not full scaffolding by default

### 3. Make Morphology Actionable
Hebrew morphology should not live in separate “grammar mode”.

Лучший pedagogical UX:
- learner clicks a form in a real sentence
- sees lemma, pattern, explanation, translation note
- can bookmark or practice it

### 4. Support Teacher-Led Differentiation
Teacher should be able to produce:
- easier version
- standard version
- technical/professional version
- cohort-specific variant

without rebuilding the lesson from zero.

### 5. Keep Assessment Close to Learning Objects
Assignments and checks should stay close to:
- package
- text segment
- video segment
- glossary focus

This prevents LMS-style fragmentation.

## Integration Recommendations

## Integration Strategy
Интеграции должны делиться на три типа:

### 1. Learning-Core Integrations
Прямо усиливают language learning:
- YouTube / hosted video
- captions and transcript sources
- H5P-style interactive content
- TTS/STT providers

### 2. Collaboration Integrations
Усиливают group interaction and content discussion:
- Padlet-type boards
- discussion boards
- annotation/collaboration spaces

### 3. Institutional Delivery Integrations
Нужны для assignment and course operations:
- Google Classroom
- LTI 1.3 / LTI Advantage-compatible LMS ecosystems

## What to Integrate First
- YouTube / video ingestion with transcript and segment annotations
- H5P-class interactive video/content model
- Google Classroom / LTI-style assignment publishing hooks
- Padlet-style collaboration link-outs with governance wrappers

## What Not to Do Early
- dozens of shallow integrations
- arbitrary web embeds without lifecycle/provenance handling
- “paste any link and hope”
- integrations that bypass review, assignment or privacy rules

## Premium UX Recommendations by Content Modality

### Text
- adaptive simplification
- glossary-aware reading
- morphology drilldown
- teacher notes
- student notes

### Video
- transcript + segment bookmarks
- captions track logic
- freeze/extract sentence
- push segment to glossary or assignment
- interactive checkpointing

### Audio
- aligned transcript
- controlled replay
- optional pronunciation shadowing
- phrase-level loop mode

### Collaborative Board
- use as extension surface, not primary content truth
- tie board item back to package, lesson or assignment
- preserve moderation and exportability

## Governance Rules for Premium UX
- No publish without review state.
- No trust signal without provenance basis.
- No external integration object should become first-class learning content without import or reference discipline.
- Teacher-facing automation must be reviewable.
- Student-facing explanations must remain pedagogically staged, not dumped as raw AI output.

## Design System Recommendations

### Typography
- Use Hebrew-optimized typography with strong readability at both large and dense settings.
- Keep distinct rhythm between Hebrew text regions and RU explanatory regions.
- Avoid over-stylized display fonts in learning surfaces.

### Color and Density
- Student surfaces: calmer, lower density, strong action hierarchy
- Teacher/reviewer surfaces: denser, stronger state colors, clearer blocker semantics

### Icons and Directionality
- Build explicit bidirectional icon rules
- Validate arrows, step flows, breadcrumbs and side panels in RTL/LTR mixed conditions

### Motion
- Prefer purposeful motion:
  - panel reveal
  - state transition
  - continuity cue
- Avoid decorative micro-animations

## Implementation Priorities

### P0
- guided reading as flagship surface
- morphology/glossary/niqqud click layer
- adaptive post-reading practice + SRS
- teacher five-step authoring studio
- review/versioning authority layer
- lesson package model
- LTI foundation

### P1
- interactive video layer
- social annotation
- collaborative board extension layer
- richer analytics
- speaking workflows

### P2
- Classroom institutional adapters
- advanced multimodal document study
- deeper peer workflows
- semi-automated curriculum assembly

## Free-First Design Constraints for Premium Product Planning
Premium не должен автоматически означать expensive-first.
Для этого продукта нужен free-first / low-cost bias:
- сначала использовать open standards и free-capable integration models;
- freemium surfaces подключать как optional extension layer;
- paid/licensed dependencies оправдывать только тогда, когда они усиливают institutional scale, governance или authoring productivity beyond free baseline.

Для этого research layer используется следующая vocabulary:
- `verified free`
- `verified freemium`
- `verified paid/licensed`
- `uncertain / institution-dependent`

Design implication:
- core pedagogical truth должна жить в продукте и не зависеть от paid-only connector;
- premium UX должен быть возможен на free/open baseline, даже если later institutional rollout добавит paid adapters;
- если workflow collapses без paid vendor feature, это architectural smell, а не premium strategy.

## Explicit Anti-Patterns for Hebrew-First UX
- one universal screen for all roles
- AI-chat-first IA
- autonomous AI publishing
- bare YouTube embed without learning layer
- Padlet as course storage or curriculum truth
- speaking-first expansion before reading/morphology/document core is stable
- LLM-only handling for Hebrew morphology, niqqud and document parsing
- RTL-afterthought layout logic
- hidden provenance, review or publish state
- external tool state replacing in-platform package authority

## Recommendation Status Semantics
Чтобы не смешивать research direction и execution status, в этом документе используются такие reading rules:

- `recommended`: strong direction that should guide future blueprint and roadmap work
- `proposed`: promising direction that still needs prioritization and execution shaping
- `not yet execution-frozen`: idea is valuable, but current repo should not treat it as committed delivery shape

Для текущего research layer:
- role-based workspaces: `recommended`
- lesson package as canonical learning object: `recommended`
- three-pane student workspace: `recommended`
- five-step teacher authoring studio: `recommended`
- reviewer / QA as mandatory layer: `recommended`
- richer modality variants and later premium enrichments: `proposed`
- advanced multimodal or semi-automated assembly flows: `not yet execution-frozen`

## Explicit Recommendations on YouTube, Padlet and Similar Integrations

### YouTube
Стоит поддержать, но как governed learning asset:
- ingest by video URL or curated playlist
- store metadata, captions, transcript provenance
- segment clips pedagogically
- attach tasks and glossary to segments
- prefer distraction-reduced embedded playback when possible

### Padlet
Стоит поддержать как collaborative extension, но не как source of truth:
- teacher can link a board to a package or assignment
- student can open board from a lesson context
- contributions should be referenceable from platform objects
- governance and moderation rules must remain in-platform

### H5P-Class Interactive Content
Очень подходит как model:
- interactive video
- embedded checks
- reusable content objects
- LMS-compatible distribution

Но критично:
- do not offload the entire learning experience out of platform

## Recommended Product Rule
Сильная платформа для Hebrew-first language learning должна относиться к тексту, видео, glossary, review и assignments как к одной связанной системе.

Если интеграция:
- усиливает continuity,
- усиливает adaptation,
- усиливает teacher productivity,
- усиливает learner retrieval,
- не ломает governance,

то её стоит внедрять.

Если интеграция:
- увеличивает surface chaos,
- уводит content truth наружу,
- создаёт moderation/privacy debt,
- не усиливает learning loop,

то её нужно отложить.

## Sources
- Step-0 concept files in `Подготовка/Step_0/`
- [UI_UX_EXECUTION_PLAN.md](UI_UX_EXECUTION_PLAN.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- UNESCO Guidance for Generative AI in Education and Research: https://www.unesco.org/en/digital-education/ai-future-learning/guidance
- Google Classroom CourseWork integration: https://developers.google.com/workspace/classroom/guides/coursework-integration
- Google Classroom API resources: https://developers.google.com/classroom/add-ons/best-practices/key-considerations
- YouTube Player parameters: https://developers.google.com/youtube/player_parameters
- YouTube Data API captions: https://developers.google.com/youtube/v3/docs/captions
- YouTube Player for Education: https://blog.youtube/news-and-events/player-for-education-making-edtech-better-for-learners/
- YouTube classroom/learning context: https://blog.youtube/news-and-events/enriching-classrooms-with-music-education-on-youtube/
- H5P Interactive Video: https://h5p.org/interactive-video
- H5P subtitles/captions: https://help.h5p.com/hc/en-us/articles/25322748576669
- H5P supported external video platforms: https://help.h5p.com/hc/en-us/articles/25222952007069-Supported-External-Video-Platforms
- Padlet collaboration sharing: https://padlet.help/l/en/article/9mc9ch5jkm-padlet
- Padlet Sandbox: https://padlet.help/l/en/article/8izrmuejli-hva-er-padlet-sandbox
- Padlet Google Classroom add-on: https://padlet.help/l/en/article/r95py64y00-google-classroom-add-on
- Padlet rostering: https://padlet.help/l/en/article/y9qmosqd5y-google-workspace-and-classroom-rostering
- 1EdTech interoperability standards: https://www.1edtech.org/specifications
- LTI certification and adoption: https://www.1edtech.org/certification/lti
- Captioned video meta-analysis: https://www.sciencedirect.com/science/article/abs/pii/S0346251X13001012
- Vocabulary and subtitled video review: https://www.mdpi.com/2079-8954/10/5/133
- Audiovisual input meta-analysis: https://www.cambridge.org/core/services/aop-cambridge-core/content/view/9B61BAEF14F110F01148E398D171634A/S0272263126101612a.pdf/div-class-title-the-effects-of-audiovisual-input-on-second-language-learning-span-class-italic-a-meta-analysis-span-div.pdf
