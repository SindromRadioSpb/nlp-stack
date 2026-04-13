# Integration Playbook — Hebrew-first Premium Learning Platform

## Purpose
Этот документ задаёт практические рекомендации по тому, какие интеграции стоит поддерживать в premium Hebrew-first платформе, как их упаковывать в UX и какие governance rules обязательны.

Это не implementation spec и не активный patch-plan. Это supporting product/UX research layer.

## Status and Boundary
Этот документ описывает integration strategy и product-policy recommendations.
Он не фиксирует уже реализованный runtime scope и не должен читаться как подтверждение того, что перечисленные integrations уже поддерживаются mainline приложением.

Execution truth по текущему runtime perimeter остаётся в:
- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/UI_UX_EXECUTION_PLAN.md`
- `docs/EPIC_PATCH_REGISTER.md`

Если интеграция описана здесь, но не отражена в execution documents, это recommendation layer, а не implemented capability.

## Free-First Integration Policy
Для этого продукта нужен free-first / low-cost bias.

Правило выбора:
- сначала поддерживать open standards и free-capable integration models;
- freemium services использовать как bounded extension, а не как platform dependency;
- paid/licensed integrations подключать тогда, когда они реально нужны для institutional rollout, governance, rostering или hosted operational convenience.

Базовый принцип:
- canonical learning truth хранится in-platform;
- внешние сервисы расширяют modality, collaboration или institutional delivery;
- core package lifecycle не должен зависеть от платного vendor feature.

## Cost Classes and Verification Vocabulary
- `verified free` — официально доступно в free/open form по проверенным источникам
- `verified freemium` — базовый доступ есть, но существенные ограничения или premium tiers подтверждены
- `verified paid/licensed` — production-relevant use явно требует лицензии, подписки или certification fee
- `uncertain / institution-dependent` — доступность зависит от типа учреждения, лицензии или deployment context и не должна описываться как universally free

## Integration Cost Class Matrix
| Integration family | Cost class | Notes |
|---|---|---|
| YouTube IFrame Player API | `verified free` | Free embed/player layer with standard policy constraints |
| YouTube Data API | `uncertain / institution-dependent` | Usable at low scale, but quota and operational limits matter |
| H5P core / self-hosted model | `verified free` | Open-source core model is available without hosted dependency |
| H5P.com hosted plans | `verified paid/licensed` | Hosted premium/commercial offering |
| Padlet free/basic usage | `verified freemium` | Free tier exists, but limited and not suitable as system of record |
| Padlet school / rostering deployments | `verified paid/licensed` | Institutional deployment, rostering and managed rollout are commercial |
| Google Workspace for Education Fundamentals / basic Classroom access | `uncertain / institution-dependent` | Availability depends on institution qualification and setup |
| Google Classroom add-ons / richer premium capabilities | `verified paid/licensed` | Add-on and premium ecosystem capabilities are license-dependent |
| LTI 1.3 standard | `verified free` | Open interoperability standard |
| 1EdTech certification | `verified paid/licensed` | Certification is separate from free use of the standard |
| xAPI spec | `verified free` | Open specification |
| Caliper spec | `verified free` | Open specification |
| Hypothesis free web/app baseline | `verified freemium` | Free baseline exists; enterprise/LMS depth differs |
| Hypothesis LMS / enterprise workflows | `verified paid/licensed` | Institutional integration and dashboards are commercial |
| Zapier baseline automation | `verified freemium` | Free tier exists but should not be a core architecture dependency |

## Integration Classification

### Tier A — Core Learning Integrations
Эти интеграции прямо усиливают learning loop.

Сюда входят:
- YouTube and hosted video
- captions and transcript tracks
- H5P-style interactive video/content
- TTS/STT
- dictionary/term resources

### Tier B — Collaboration Integrations
Усиливают reflection, discussion, social construction of meaning.

Сюда входят:
- Padlet-style boards
- collaborative whiteboards
- social annotation or commenting tools

### Tier C — Delivery / Institutional Integrations
Усиливают assignment, roster and distribution workflows.

Сюда входят:
- Google Classroom
- LTI-compatible LMS
- rostering systems

## Integration Source-of-Truth Matrix
| Layer | System of Record | What May Be External | What Must Return In-Platform |
|---|---|---|---|
| Canonical lesson/package truth | `LessonPackage` / package lifecycle | Source media links, external board links, LMS destinations | Review state, version history, glossary, tasks, publishability |
| Video modality | In-platform package + transcript/provenance metadata | YouTube hosting, hosted player delivery | Segment mapping, caption provenance, glossary/task linkage |
| Collaboration layer | In-platform assignment/package context | Padlet-class boards, annotation tools | Moderation status, assignment accountability, references |
| Institutional delivery | In-platform package and assignment authority | Classroom/LTI destinations, roster adapters | Publish state, due intent, learner-facing canonical return path |
| Telemetry and analytics | In-platform learning events and summaries | xAPI/Caliper export targets, institutional dashboards | Operational truth, package-linked evidence, reviewable metrics |

## Integration Decision Rules

### Approve First
Интеграцию стоит поддерживать раньше, если она:
- supports actual learning actions, not vanity embeds
- preserves object-level linkage to package/lesson/assignment
- supports teacher workflow and reuse
- allows moderation, provenance and export
- does not bypass review/publish discipline

### Delay
Интеграцию стоит отложить, если она:
- creates a disconnected mini-app
- has weak moderation/privacy controls
- cannot be tied back to `ContentPackage` and assignment model
- overwhelms beginner UX
- increases operational debt more than learning value

## YouTube / Video Integration Recommendations

## Why It Matters
Video is high-value for:
- listening comprehension
- pronunciation awareness
- vocabulary acquisition
- cultural and pragmatic exposure
- authentic input

Research-backed implication:
- captioned and subtitled audiovisual input supports vocabulary and comprehension,
- but the platform should control how support layers appear by level and task.

## Recommended Product Model
Treat YouTube video as a structured learning asset.

Not just:
- embed video

But:
- ingest metadata
- ingest or attach caption tracks
- map transcript to segments
- bind segments to glossary items
- attach teacher prompts and checks
- route segments into assignments and review objects

## YouTube as Structured Learning Asset
YouTube should be treated as a modality extension, not as content truth.

Authority rules:
- package truth remains in-platform;
- transcript provenance must remain visible;
- caption source must be distinguishable;
- teacher annotations and learning tasks should attach to package-linked segments, not float as platform-less notes.

Free-first note:
- player layer is `verified free`;
- metadata/caption operations are workable at modest scale, but Data API usage is `uncertain / institution-dependent` because quota and operational limits may become binding.

## P0 UX
- import by URL or playlist
- video metadata card
- caption language indicator
- transcript panel
- segment bookmarks
- “send segment to glossary”
- “create task from segment”
- distraction-reduced player embedding when possible

## P1 UX
- interactive segment questions
- segment replay loop
- teacher annotation layer
- learner note anchors
- vocabulary harvest queue
- assignment submission against a specific segment

## Governance Rules
- Do not treat arbitrary auto-generated captions as canonical truth.
- Keep transcript provenance visible.
- Distinguish:
  - official creator captions
  - uploaded teacher captions
  - system-derived transcript
- If caption quality is weak, mark it operationally.

## Product Opportunity
The platform can outperform generic language apps by turning authentic video into:
- segmented reading/listening material
- vocabulary mining source
- reviewable assignment object
- teacher-authored bilingual lesson

## Padlet / Collaborative Board Recommendations

## Why It Matters
Collaborative boards are useful for:
- brainstorming
- peer response
- visual vocabulary walls
- writing feedback
- group discussion around text/video
- project-based learning

## Right Product Position
Padlet-class tools should be extension surfaces, not the main content truth layer.

Use them for:
- social response
- asynchronous collaboration
- ideation
- reflection artifacts

Do not use them as:
- canonical package storage
- review system of record
- curriculum structure

## Padlet as Collaborative Extension, Not System of Record
Padlet-class surfaces полезны, когда продукту нужен collaborative extension layer:
- brainstorm around package;
- reflection wall;
- peer evidence collection;
- visual discussion surface.

Но они не должны становиться:
- course storage;
- assignment truth;
- review queue;
- package lifecycle authority.

Cost note:
- basic/free use: `verified freemium`
- school-managed, rostering and institutional rollout: `verified paid/licensed`

## Recommended UX Pattern
- Teacher links a board to a lesson, package or assignment.
- Student opens board from in-platform context.
- Platform shows why the board exists:
  - brainstorm
  - reflection
  - peer examples
  - evidence collection
- Platform retains the canonical assignment/package status internally.

## Premium Version of This Pattern
- board preview card in the workspace
- clear objective and expected output
- back-link to in-platform assignment
- moderation hint
- export or snapshot reference into audit/review where needed

## Governance Rules
- external board participation must not erase in-platform accountability
- use clear visibility rules
- preserve teacher moderation
- do not hide critical graded activity entirely outside the platform

## Social Annotation Strategy
Для social annotation лучше придерживаться такого порядка:
1. native annotation baseline or free baseline first
2. package-linked annotation flows second
3. LMS-linked or enterprise annotation depth later

Это позволяет не ставить canonical learning loop в зависимость от premium LMS plugins.

Working rule:
- annotation must attach to package object, text unit, video segment or assignment context;
- paid annotation ecosystems можно добавлять позже как institutional convenience layer;
- annotation history and moderation signal должны быть recoverable in-platform.

Hypothesis note:
- free baseline: `verified freemium`
- LMS / enterprise depth: `verified paid/licensed`

## H5P-Class Interactive Content Recommendations

## Why H5P-Class Model Fits Well
H5P shows a strong pattern for:
- interactive video
- reusable content objects
- embedded checks
- LMS-friendly packaging

For this platform, the value is not “add H5P everywhere”, but:
- learn from the interaction model
- support equivalent reusable interactive learning objects
- allow future packaging/distribution compatibility

## H5P-Inspired Native Model vs Hosted H5P.com Dependency
Правильная стратегия здесь не “завязать premium UX на hosted H5P.com”, а взять interaction grammar и сохранить native/open path жизнеспособным.

Следствие:
- H5P-style mechanics полезны как design reference;
- package-aware interactive objects желательно проектировать так, чтобы self-hosted or native path оставался доступным;
- H5P.com hosted layer можно рассматривать как acceleration option, но не как обязательную основу продукта.

Cost note:
- H5P core / self-host path: `verified free`
- H5P.com hosted plans: `verified paid/licensed`

## Recommended Use Cases
- video checkpoints
- reading comprehension micro-prompts
- inline vocabulary practice
- sequence/order tasks
- quick grammar recognition checks

## Governance Rule
Interactive objects should still be attached to:
- package
- lesson
- assignment
- review state

Not float as isolated widgets.

## Google Classroom / LTI / Institutional Delivery Recommendations

## Why It Matters
For institutional use, the platform becomes much stronger if teachers can:
- publish assignments outward
- sync course structures or rosters
- deliver links and graded tasks into classroom ecosystems

## Recommended Product Model
Keep the platform as the learning and content truth layer.
Use Classroom/LTI as delivery and institutional interoperability layer.

## LTI 1.3 as Baseline Interoperability Target
LTI 1.3 стоит рассматривать как baseline interoperability target, а не как optional afterthought.

Причина:
- standard interoperability keeps the product portable across LMS ecosystems;
- it reduces vendor-specific coupling;
- it allows institutional rollout without surrendering pedagogical truth.

Cost note:
- LTI 1.3 standard itself: `verified free`
- formal certification: `verified paid/licensed`

## Google Classroom as Adapter, Not Content Truth
Google Classroom полезен как institutional adapter, но не должен становиться content truth layer.

Это означает:
- package lifecycle lives in-platform;
- publish/review authority lives in-platform;
- Classroom receives delivery artifacts, links, due context or institutional mapping.

Cost note:
- Education Fundamentals/basic Classroom availability: `uncertain / institution-dependent`
- add-ons and richer commercial/institutional capabilities: `verified paid/licensed`

### Good Model
- teacher creates/adapts inside platform
- teacher publishes to Classroom or LMS
- student opens linked content back in platform
- assignment state can be reflected outward where needed

### Bad Model
- platform becomes only a content attachment factory
- assignment truth fragments across systems

## Recommended Priority
1. outbound assignment publishing
2. roster/course mapping
3. grade/passback or submission sync
4. richer add-on embedding

## Governance Rules
- keep one system of pedagogical truth
- keep one review/publication authority
- external delivery should not bypass internal review gate

## xAPI / Caliper as Telemetry and Institutional Analytics Layer
xAPI и Caliper стоит трактовать как telemetry/export layer, а не как primary IA.

Они полезны для:
- institutional analytics exchange;
- evidence export;
- interoperability with wider learning ecosystems.

Но они не должны заменять:
- in-platform operational truth;
- package-linked learning evidence;
- reviewer-visible causality and package lifecycle semantics.

Cost note:
- xAPI spec: `verified free`
- Caliper spec: `verified free`

## Suggested Integration Roadmap

### Wave 1
- YouTube/video objects
- transcript/caption discipline
- H5P-style interactive segment model

### Wave 2
- Padlet-style collaboration attachments
- Google Classroom course work publishing
- roster-aware assignment targeting

### Wave 3
- fuller LTI-based institutional interoperability
- richer bidirectional progress exchange
- domain-specific content provider integrations

## UX Patterns by Integration Type

### Video
- import card
- transcript side panel
- segment rail
- vocabulary extraction actions
- assignment hooks

### Collaborative Board
- objective card
- open in external tool
- evidence or outcome linked back in platform
- moderation status

### LMS / Classroom
- publish wizard
- destination selector
- due date and cohort mapping
- return link preview
- delivery status and sync log

## Anti-Patterns
- giant “integrations marketplace” before high-value flows are clear
- exposing raw provider complexity to students
- letting integrations define IA
- mixing admin/provider configuration into teacher learning surfaces
- pretending all integrations are equally important
- external SaaS as canonical lesson storage
- bare YouTube embed without learning layer
- Padlet as review queue or package truth
- privacy-sensitive learner data pushed out without governance
- depending on LMS premium features to preserve core pedagogical truth
- vendor analytics dashboards replacing internal telemetry and evidence model

## Privacy / Moderation / Governance Anti-Patterns
- exporting student-facing content to external tools without visible moderation rules
- sending learner data to third-party services by convenience rather than explicit purpose
- collapsing review/version/publish evidence into opaque vendor logs
- treating external transcript or caption artifacts as canonical without provenance labeling
- allowing collaborative surfaces to bypass teacher moderation or reviewer accountability
- using automation brokers as hidden core infrastructure instead of bounded helper tooling

## Minimum Integration UX Quality Bar
Каждая интеграция должна отвечать на пять вопросов:
1. What learning workflow does it improve?
2. Which role benefits first?
3. What object does it attach to?
4. What trust/provenance metadata is visible?
5. How does it fail gracefully?

If those answers are weak, the integration is not ready.

## Recommended Strategic Position
The strongest premium differentiation is not “many integrations”.
It is:
- deeply integrated few high-value modalities,
- wrapped in strong pedagogy,
- tied to glossary/review/assignment continuity,
- protected by governance and explainability.

## Sources
- [PREMIUM_UI_UX_LANGUAGE_LEARNING_RECOMMENDATIONS.md](PREMIUM_UI_UX_LANGUAGE_LEARNING_RECOMMENDATIONS.md)
- Google Classroom CourseWork integration: https://developers.google.com/workspace/classroom/guides/coursework-integration
- Google Classroom API resources: https://developers.google.com/classroom/add-ons/best-practices/key-considerations
- YouTube Player parameters: https://developers.google.com/youtube/player_parameters
- YouTube Data API captions: https://developers.google.com/youtube/v3/docs/captions
- YouTube Player for Education: https://blog.youtube/news-and-events/player-for-education-making-edtech-better-for-learners/
- H5P Interactive Video: https://h5p.org/interactive-video
- H5P subtitles/captions: https://help.h5p.com/hc/en-us/articles/25322748576669
- H5P external video support: https://help.h5p.com/hc/en-us/articles/25222952007069-Supported-External-Video-Platforms
- Padlet sharing/collaboration: https://padlet.help/l/en/article/9mc9ch5jkm-padlet
- Padlet Sandbox: https://padlet.help/l/en/article/8izrmuejli-hva-er-padlet-sandbox
- Padlet Google Classroom add-on: https://padlet.help/l/en/article/r95py64y00-google-classroom-add-on
- Padlet rostering: https://padlet.help/l/en/article/y9qmosqd5y-google-workspace-and-classroom-rostering
- 1EdTech standards: https://www.1edtech.org/specifications
- 1EdTech specification use/license note: https://www.1edtech.org/policy/how-to-use-1edtech-documents
- Caliper overview: https://www.1edtech.org/standards/caliper
- Caliper certification: https://www.1edtech.org/certification/caliper
- xAPI official test/conformance tooling: https://lrstest.adlnet.gov/
- xAPI adopter registry and conformance context: https://adopters.adlnet.gov/about
- Hypothesis pricing and package tiers: https://web.hypothes.is/pricing-page/
- Hypothesis web vs LMS apps: https://web.hypothes.is/help/what-are-the-differences-between-the-hypothesis-web-and-lms-apps/
- Hypothesis LMS and integrations: https://web.hypothes.is/tools-plug-ins-and-integrations/
