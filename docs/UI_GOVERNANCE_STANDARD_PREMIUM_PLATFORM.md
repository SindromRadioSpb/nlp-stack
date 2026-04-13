# UI Governance Standard for Premium Educational Platform

## 1. Purpose and status of the document

### Purpose
Этот документ задаёт внутренний нормативный стандарт для проектирования и реализации UI браузерной образовательной платформы professional premium уровня.

Он нужен, чтобы команда могла:
- проектировать интерфейсы без дрейфа в portal-first и marketing-first решения;
- проводить design review по единым критериям;
- синхронизировать product, design, frontend и QA;
- принимать решения по новым экранам, паттернам и компонентам без UI-фрагментации;
- удерживать desktop web и mobile web как равноприоритетные контуры.

### Status
Статус документа: `governance standard`.

Это не:
- обзорный research summary;
- visual moodboard;
- patch-plan;
- runtime status document;
- полная implementation spec на уровень пиксельных решений.

### Primary audience
- Product
- Design
- Frontend
- QA
- Architecture / UX governance

### Scope
Документ регулирует:
- product-facing IA и navigation;
- workspace architecture;
- screen logic;
- component governance;
- state/resilience behaviour;
- accessibility, multilingual, RTL/LTR;
- mobile/desktop continuity;
- trust, privacy and serious-product constraints.

Вне scope:
- brand marketing pages as separate growth/marketing system;
- detailed visual asset production;
- per-feature engineering tickets;
- runtime claims about already shipped functionality.

## 2. Product and UX assumptions

Платформа рассматривается как:
- browser-first product for desktop web and mobile web;
- serious premium educational workspace, а не casual EdTech app;
- object-centric system with structured learning, practice, progress, feedback and return-to-context;
- multilingual platform with Hebrew, Russian and English implications;
- role-based system with dedicated learner, teacher, reviewer and admin surfaces.

Ключевые product assumptions:
- authenticated product должен быть workspace-first;
- marketing/discovery surfaces и product workspace не должны сливаться;
- основная логика продукта строится вокруг structured learning objects;
- progress, feedback, next step и return-to-context являются core UX responsibility;
- teacher/admin flows являются first-class, а не secondary back-office afterthought.

### Assumed object model
`Program -> Course -> Module -> Lesson Package -> Assignment -> Progress / Feedback / Review`

### Assumed workspace split
- public discovery / catalog / program marketing;
- authenticated learner workspace;
- authenticated teacher authoring workspace;
- authenticated reviewer / governance workspace;
- authenticated admin / operations workspace.

## 3. Core design principles

### Principle summary
1. Workspace-first inside the product
2. Object-centric IA over menu-centric sprawl
3. Continue learning and next action are mandatory
4. Progress must be visible beyond the lesson screen
5. Practice is a first-class surface
6. Desktop and mobile web are dual-priority
7. Accessibility is baseline quality
8. Multilingual and RTL/LTR are structural, not decorative
9. Trust, auditability and predictability are part of premium UX
10. Teacher/admin flows are product-critical
11. Visual premium comes from structure, not decoration
12. Design system must be token-based and governed

### Principles table
| Principle | Why it matters | Prevents | Affects |
|---|---|---|---|
| Workspace-first | Serious learning needs continuity, context and repeatable actions | portal-like fragmentation after login | IA, dashboards, lesson flow, navigation |
| Object-centric IA | Users operate on courses, packages, assignments, reviews and progress, not menus | role/menu sprawl and brittle routing | IA, search, deep links, component hierarchy |
| Strong next action | Learning products fail when users do not know what to do next | passive browsing and low completion | dashboards, notifications, lesson exits |
| Visible progress | Progress must orient behaviour, not decorate one screen | hidden status and broken continuity | dashboard, lesson, practice, profile |
| Practice as first-class | Retrieval and feedback loops are core to learning effectiveness | content-only product with weak retention | lesson, drills, review queues, analytics |
| Dual-priority web | Mobile web is not a compressed desktop | broken phone workflows and false responsiveness | layout, nav, forms, tables, exercises |
| Accessibility baseline | Accessibility failures degrade everyone’s UX | expensive late-stage rewrites | components, focus, motion, semantics |
| Structural multilinguality | Hebrew/Russian/English mixed flows break weak systems fast | broken bidi layouts and unreadable content | layout, typography, forms, tables, search |
| Trust and predictability | Serious education products must feel reliable | manipulative UX and opaque system states | states, permissions, confirmations, logs |
| Teacher/admin parity | Production education platform quality depends on non-learner flows | underpowered authoring and operational debt | dashboards, IA, permissions, review flows |
| Structural premium | Premium look comes from hierarchy, density discipline and trust | decorative but low-utility UI | visual language, dashboards, states |
| Governed design system | Product scale without governance creates UI fragmentation | component drift and inconsistent behaviour | frontend, QA, design ops |

### Principle rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CORE-01 | Product UI is workspace-first after authentication | MUST | Premium educational UX requires continuity and action-oriented context | all authenticated surfaces | persistent workspace framing and context rails | compact but persistent workspace entrypoints | reduce cognitive switching and preserve focus order | workspace layout must remain direction-safe in both LTR and RTL | dashboards, course, lesson, practice, review | authenticated user can always identify active workspace and next action in 3 seconds | portal logic inside product workspace | marketing/discovery may stay portal-style before login |
| CORE-02 | UI must follow object-centric structure | MUST | Objects create stable routing, permissions and searchability | IA, navigation, routing, dashboards | object hierarchy visible through side nav, breadcrumbs or contextual headers | object hierarchy exposed through stacked navigation and sheets | semantic grouping improves navigation for assistive tech | labels, breadcrumbs and hierarchy must remain stable across mixed scripts | course page, lesson page, assignments, review | every primary screen declares a primary object and parent object | menu-only navigation without object context | shallow single-purpose utilities may omit full hierarchy |
| CORE-03 | Practice and feedback are first-class product surfaces | MUST | Learning effectiveness and return behavior depend on them | learner flows, teacher flows | dedicated practice and feedback surfaces with visible status | dedicated review/practice entrypoints, not hidden tabs | feedback timing and error handling must be readable and keyboard reachable | answer language and UI language must not collapse into one ambiguous layer | drills, quizzes, assignments, feedback views | learner can reach current practice and latest feedback from home and lesson | content-only lesson experience | micro-content previews may defer practice entry if clearly marked |

## 4. Information architecture rules

### Governing model
IA регулирует:
- what exists;
- how objects relate;
- where users can find them;
- where authority sits.

Navigation регулирует:
- how users move through IA.

Они не одно и то же.

### Canonical object model
- Program
- Course
- Module
- Lesson Package
- Assignment
- Practice / Assessment
- Feedback
- Progress
- Review / Governance object

### IA laws
- Product IA must be object-centric first, role-aware second.
- Roles should change visibility, controls and default entrypoints, not destroy object continuity.
- Portal and workspace must be distinct IA layers.
- Search must resolve to meaningful objects, not page dumps.
- Navigation depth should stay shallow enough for orientation, but hierarchy must remain explicit.

### IA structure guidance
| Need | Preferred pattern | Avoid |
|---|---|---|
| Object parent chain | breadcrumbs + contextual header | hidden hierarchy inside tabs only |
| Parallel sub-areas within object | tabs or segmented controls | overloading side nav for everything |
| Dense filtering/search | filter panel + applied chips + searchable lists | giant card galleries without faceting |
| Persistent workspace sections | side navigation on desktop | deep menu nesting beyond 3 levels |
| Narrow mobile context | stacked drill-in navigation + bottom entrypoints | desktop side nav collapsed into unusable hamburger-only maze |

### IA rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IA-01 | Portal and authenticated workspace must be separate IA layers | MUST | Marketing and learning/productive work have different cognitive modes | discovery, auth shell, product workspace | separate nav models and layout shells | separate mobile nav models and handoff entrypoints | reduces orientation loss | language/direction switching must not cross-contaminate portal and workspace shells | home, catalog, dashboard, lesson | after login, user lands in workspace logic, not marketing navigation | same top-level site nav reused inside product | limited onboarding bridges may link both layers if explicit |
| IA-02 | Primary product hierarchy follows object model | MUST | Stable IA supports search, deep links and governance | all product modules | object chain visible in headers/breadcrumbs | object chain visible through stacked titles and back path | helps assistive tech announce context | mixed-script object labels must remain readable and ordered | course, module, lesson, assignment, review | every core screen maps to a primary object and parent chain | role-only IA without object chain | standalone settings/utilities can be flatter |
| IA-03 | IA overload must be reduced by progressive disclosure | SHOULD | Serious products need depth without exposing all depth at once | dashboards, object pages, admin surfaces | filters, panels and advanced controls can stay secondary | advanced controls move into drawers/sheets | lowers cognitive load | avoids bidi clutter in dense regions | search, dashboards, settings | novice user can complete top task without opening advanced controls | exposing every filter, stat and tool at once | expert-heavy admin screens may surface more by default if role-specific |

## 5. Navigation rules

### Navigation model
- Primary navigation: role/workspace level
- Secondary navigation: within object family
- In-object navigation: lesson sections, tabs, practice steps

### Required signals
- `you are here`
- `what object is open`
- `what changed`
- `what is next`
- `how to return`

### Patterns
- Desktop: top-level workspace nav + side/context nav where needed
- Mobile: bottom nav for high-frequency areas + drawers/sheets for context-heavy branches
- Deep links must preserve object and state context where possible
- Resume patterns must reopen the user into the correct object and substate

### Navigation rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NAV-01 | Navigation must preserve return-to-context | MUST | Learning and authoring flows are interrupted frequently; users must recover state fast | lesson, practice, review, dashboards, notifications | reopening preserves object, section and last meaningful position | reopening preserves object and last meaningful section via stacked navigation or resume CTA | maintain predictable focus target after return | restored state must preserve directionality and text context | continue learning, notifications, recent items | user can leave and resume without re-finding the object manually | send user back to generic dashboard every time | destructive context changes may require explicit restart |
| NAV-02 | Mobile primary navigation uses a small number of high-frequency destinations | MUST | Phone UX breaks when all desktop destinations are exposed equally | mobile authenticated product | n/a | bottom nav or similarly reachable primary nav limited to core destinations | larger targets and predictable reach zones | icon mirroring and label alignment must respect bidi rules | dashboard, catalog, learning, practice, profile | all bottom-nav items are thumb-reachable and map to high-frequency tasks | giant hamburger menu as only primary navigation | low-frequency operational apps can use alternate mobile nav if justified |
| NAV-03 | Breadcrumbs, tabs and filters are chosen by purpose, not habit | SHOULD | Wrong navigation primitive creates orientation debt | object pages, search, admin | breadcrumbs for hierarchy, tabs for peer sections, filters for result refinement | stacked titles/back path + segmented controls + filter sheets | semantics must reflect control type | tab order and breadcrumb order must survive RTL/LTR correctly | search results, course pages, settings | each primitive matches one information problem | using tabs as breadcrumbs or filters as navigation | single-surface utilities may simplify primitives |

## 6. Dashboard rules

### Dashboard definition
Dashboard is an action-oriented control surface, not a visual summary board and not a portal substitute.

### Mandatory dashboard qualities
- continue/restart entrypoint;
- visible progress and pending work;
- recent feedback and blockers;
- actionable next step;
- role-appropriate operational status.

### Role differences
- Learner dashboard: continue learning, due practice, recent feedback, recommended next step
- Teacher dashboard: drafts, review blockers, upcoming grading, content readiness, cohort signal
- Admin/operations dashboard: system scope, assignments, risks, institutional constraints, audit-sensitive actions

### Dashboard rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DASH-01 | Dashboards must be action-oriented | MUST | Dashboards should reduce work initiation friction | learner, teacher, admin dashboards | top area shows actionable cards/rows with direct entry | top area shows resume and due actions before secondary info | actions need clear labels and keyboard/focus order | labels and progress tokens must remain readable in mixed-language UI | dashboard, home, teacher home | first viewport contains next actions, not only KPI decoration | dashboard as a wall of cards and stats | executive analytics dashboards may carry more summary data if primary actions remain visible |
| DASH-02 | Dashboard blocks are prioritized by urgency and continuity | MUST | Premium UX requires immediate orientation | all dashboards | urgent, due, blocked and recent items appear above passive discovery | same ordering, compacted for small screens | urgency should not rely on color only | urgency labels must not break in bidi layouts | dashboard modules, notifications | due/blocked states appear before recommendations | equal visual weight for all widgets | discovery-first home for anonymous users only |
| DASH-03 | Dashboard density must match role productivity needs | SHOULD | Learners and operators need different information density | learner, teacher, admin | teacher/admin may use denser lists and status tables | mobile condenses to prioritized lists and expandable details | dense layouts must stay focusable and readable | table/list alignment must be direction-safe | teacher/admin workspaces | density shifts by role, not by arbitrary theme | over-cardization of operational data | small single-purpose dashboards may stay lighter |

## 7. Content delivery / lesson surfaces

### Lesson surface responsibilities
- preserve reading/viewing continuity;
- make progress visible;
- expose structure and references;
- support note-taking, highlights and review transitions;
- remain readable for long-form study.

### Long-form rules
- typography optimized for long sessions;
- constrained line length on desktop;
- stable content width on mobile;
- clear section anchors and outline;
- sticky controls limited to high-value actions;
- related context sits in asides on desktop and drawers/sheets on mobile.

### Content surface rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CONT-01 | Long-form learning content must optimize readability before ornament | MUST | Comprehension suffers fast in dense or decorative lesson screens | lesson, reading, article, document, transcript | controlled width, outline, sticky essentials, contextual aside | single-column reading with drawers/sheets for secondary context | heading hierarchy, focus order, text spacing and contrast must support sustained reading | Hebrew diacritics, line-height and alignment must be validated per direction | lesson page, reader, transcript view | 20+ minute reading remains readable on desktop and phone without layout fatigue | full-bleed decorative lesson canvas with weak typography | immersive media-only lessons may simplify text regions if task-appropriate |
| CONT-02 | Lesson surfaces must expose structure and progress in-place | MUST | Users need orientation inside long content | lesson, reader, document, video transcript | outline, section markers and progress visible alongside content | compact outline, sticky progress or section marker | landmarks and headings must be semantic | anchors and mixed-language headings must remain order-stable | lesson, outline, TOC, sticky headers | user can identify current section and remaining sections without leaving lesson | progress hidden only on dashboard | tiny micro-lessons may use simpler progress display |
| CONT-03 | Secondary context belongs beside or behind content, not instead of content | SHOULD | Glossary, references and notes are support systems | lesson, drilldown, references, notes | asides, drawers, contextual panels | bottom sheets, drawers, segmented panels | secondary regions must be reachable and dismissible via keyboard/screen reader | side panels and sheets must respect mirrored layouts where needed | glossary, notes, references, help | opening support context does not eject user from lesson | modal chaos or full-screen detours for every support action | dedicated full-screen note editor may be allowed for deep authoring |

## 8. Practice / exercises / assessment surfaces

### Required surface types
- drills
- quizzes
- assignments
- auto-graded checks
- teacher-graded tasks
- peer-reviewed tasks where governance supports them

### Core rules
- instructions must be explicit;
- feedback timing must match task type;
- retry logic must be visible;
- answer review must be calm and explanatory;
- mobile practice must avoid unnecessary friction.

### Practice rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PRAC-01 | Practice is a first-class workflow, not a lesson appendage | MUST | Learning retention depends on retrieval and feedback loops | drills, quizzes, assignments, review queues | dedicated practice surfaces and lesson-linked entrypoints | dedicated practice surfaces optimized for touch and short sessions | answer controls and feedback must be keyboard and screen-reader accessible | answer language and UI language separation must be explicit | drills, assignments, review queue | user can reach assigned and due practice directly from dashboard and lesson | practice hidden behind generic “resources” tab | tiny embedded checks may coexist if still linked to practice status |
| PRAC-02 | Feedback timing must match assessment mode | MUST | Wrong timing damages comprehension and trust | auto-graded, teacher-graded, peer-reviewed | instant for low-stakes checks, staged for richer tasks | same logic with mobile-friendly messaging | feedback must not rely on animation or color alone | mixed-language feedback must preserve clarity | answer review, submission, grading | each task type has explicit feedback timing and status | identical feedback model for all tasks | exam-simulated modes may delay feedback if clearly disclosed |
| PRAC-03 | Retry and recovery must be calm, explicit and low-friction | SHOULD | Serious UX should promote mastery, not punishment loops | drills, quizzes, assignments | visible retry path and error explanation | touch-safe retry actions and lightweight recovery | error summaries and retry controls need semantics and focus | retry labels and explanations must remain direction-safe | answer review, error states | user can recover from wrong answer, network loss or partial submit without confusion | punitive streak-style retry pressure | locked formal assessments may restrict retries by policy |

## 9. Progress, feedback and return-to-context rules

### Progress layers
- program progress
- course progress
- lesson progress
- assignment status
- practice / review due state
- feedback status

### Progress laws
- progress must be actionable;
- progress must appear in more than one place;
- resume state must return to exact object/context when feasible;
- notifications must reinforce, not replace, progress surfaces.

### Progress rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PROG-01 | Progress must be actionable rather than decorative | MUST | Users need to know what the progress means and what to do next | dashboards, lessons, courses, practice, profile | progress links to next action, due work or missing step | same behavior in compact cards or lists | progress indicators must expose text equivalents | labels and numbers must remain clear in mixed-direction content | progress bars, status chips, course overview | every visible progress signal has associated meaning and action | decorative percentage with no follow-up path | high-level executive reports may show non-actionable aggregates outside learner flows |
| PROG-02 | Resume state must preserve object and substate | MUST | Return-to-context drives continuity and completion | learner, teacher, reviewer workflows | reopen exact lesson section, draft step or review item when possible | reopen equivalent state via mobile-safe routing | restored state must keep focus and announce context | restored content must respect the original language context | continue learning, drafts, recent items | user resumes within the same object and meaningful substate | resuming only at course top page | destructive changes may intentionally reset progress with explicit notice |
| PROG-03 | Feedback visibility must be recent, local and discoverable | SHOULD | Feedback loses value when detached from the work | assignments, practice, grading, review | feedback visible in object context and dashboard summary | feedback reachable from object and home | feedback text and status need clear semantics | multilingual feedback needs clear language labelling | feedback panel, recent feedback widget | recent feedback reachable within two taps/clicks from dashboard | feedback buried in inbox-only views | archival feedback may live deeper if summaries stay visible |

## 10. Mobile web rules

### Governing mobile strategy
Mobile web is dual-priority, not fallback.

### Core mobile rules
- choose responsive vs adaptive by workflow, not ideology;
- preserve primary workflows on phone;
- use bottom-reachable controls for frequent actions;
- collapse density carefully, not blindly;
- prefer resilient, low-latency patterns;
- never break lesson readability, answer submission, progress visibility or resume flows.

### Mobile rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MOB-01 | Desktop and mobile web are dual-priority product contours | MUST | Professional learning happens across devices; mobile cannot be an afterthought | all core product surfaces | desktop may use denser multi-pane layouts | mobile must get purpose-built flows, not just compressed desktop | target sizes, focus order and reduced cognitive load become critical | bidi layout changes must be validated separately for phone and desktop | dashboard, lesson, practice, review, search | each core flow has explicit mobile acceptance criteria | “responsive” only by shrinking columns | admin-only heavy data tools may have reduced mobile depth if clearly limited |
| MOB-02 | Phone UX must preserve the critical path end-to-end | MUST | Users must be able to continue learning, submit work and resume from phone | learner core flows, key teacher actions | n/a | continue learning, lesson, practice, feedback, search and settings remain functional | touch targets, keyboard handling and focus return required | mixed-language content must not collapse in sheets, forms or result lists | continue learning, lesson, drill, feedback | key flows complete on a phone without forced desktop fallback | key actions hidden behind non-touch-optimized controls | deep operational admin tasks may degrade gracefully to read-only |
| MOB-03 | Mobile layouts prefer prioritization over miniaturization | SHOULD | Shrinking desktop UIs creates unreadable, low-trust surfaces | dense dashboards, tables, filters, settings | desktop may keep tables and side-by-side layouts | mobile transforms into lists, drawers, accordions or priority columns | transformed content must stay semantically equivalent | mobile transformations must preserve RTL/LTR reading order | tables, dashboards, search, admin | mobile presents prioritized content without horizontal chaos | tiny desktop table squeezed onto phone | specialist compare views may require horizontal scroll if disclosed and stabilized |

### Mobile implementation notes
- bottom nav for core destinations only;
- drawers/sheets for secondary context;
- segmented controls for mutually exclusive views;
- collapsible sections for long dashboards;
- forms must avoid hidden validation and keyboard traps;
- tables should convert to lists or prioritized columns;
- loading/empty/error states must be compact, explicit and retry-friendly;
- offline-like resilience means autosave, local continuity and graceful network degradation, not full offline promise.

## 11. Accessibility and inclusivity rules

### Baseline
Accessibility target: WCAG 2.2 AA equivalent baseline for browser product quality.

### Non-negotiables
- full keyboard support where interaction complexity warrants it;
- visible focus states;
- semantic headings and landmarks;
- contrast and target sizes;
- reduced-motion respect;
- accessible complex widgets;
- cognitive load reduction via clarity and progressive disclosure.

### Accessibility rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A11Y-01 | Accessibility is baseline release quality | MUST | Late accessibility retrofits are expensive and usually incomplete | all screens and components | full keyboard, focus visibility and semantic structure | touch target sizing, screen reader order and safe motion | direct baseline | bidi semantics and reading order must be validated, not assumed | all reusable components | no release of core surface without keyboard/focus/contrast review | “we’ll add accessibility later” | none |
| A11Y-02 | Complex widgets require explicit semantics and fallback behavior | MUST | Premium products often use custom panels, tabs and overlays | tabs, drawers, comboboxes, trees, compare views | desktop shortcuts cannot replace semantic support | touch interactions cannot remove accessible structure | ARIA and native semantics must reflect true widget behavior | component mirroring must not break reading or focus order | tabs, drawers, search, compare, side panels | custom widget passes keyboard and screen-reader smoke checks | visually rich widget with no semantic role or focus model | purely decorative widgets only |
| A11Y-03 | Cognitive load reduction is part of accessibility | SHOULD | Inclusive UX requires clarity, not only technical compliance | dashboards, lessons, settings, admin | chunking, headings and state clarity | chunking, collapsible structure and restrained density | helps users with attention, memory and reading challenges | mixed-language clarity is critical for cognitive load | dashboards, long-form content, forms | tasks can be understood without scanning unrelated clutter | dense ungrouped content wall | expert-only internal tools may tolerate more density if grouped well |

## 12. Multilingual, RTL/LTR and localization rules

### Strategy
Multilingual UX must be systemic. Hebrew, Russian and English create mixed-direction, mixed-typography and mixed-semantic scenarios across UI and content.

### Rules
- language switching must be explicit and predictable;
- UI locale and content language are related but not always identical;
- mixed RTL/LTR regions must preserve layout and punctuation integrity;
- components must be validated with Hebrew diacritics and mixed scripts.

### Multilingual rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| I18N-01 | Multilingual UI and content states must be modeled separately | MUST | UI locale, content language and answer language often differ | lessons, practice, search, settings, review | labels and content panes can coexist with clear language markers | same separation in mobile drawers/sheets and compact layouts | screen readers need correct language metadata where possible | mixed-direction content must not inherit the wrong container direction | lesson, search, forms, feedback | UI locale and content language remain distinguishable in the interface and code model | one global language flag for everything | monolingual utilities may simplify state |
| I18N-02 | RTL/LTR must be treated as structural layout behavior | MUST | Hebrew-first products break visibly under weak bidi handling | all layout systems and text-heavy screens | mirrored layouts where appropriate, stable alignment for mixed-script zones | same validation for phone patterns, especially lists and sheets | reading order and focus order must match visual order | direct baseline | breadcrumbs, tables, forms, search results, mixed content | components render correctly with Hebrew + Russian + English + numerals | RTL-afterthought styling with ad hoc fixes | isolated code/data blocks may remain LTR inside RTL context |
| I18N-03 | Typography and punctuation must be validated with real multilingual content | SHOULD | Fake lorem ipsum hides bidi and diacritic failures | lesson, dashboard, search, forms, notifications | use real-script test content in design/dev review | same on phone with constrained widths | improves readability and pronunciation support | ensures niqqud and punctuation remain legible | lesson, tables, notifications | test set includes Hebrew with diacritics, RU, EN, numbers, URLs | design approved only with Latin placeholders | purely iconographic controls may not require full script matrix |

## 13. Visual language rules

### Premium visual direction
Premium look must come from:
- hierarchy;
- disciplined density;
- high-quality typography;
- trustworthy states;
- restrained color system;
- clean data presentation.

Not from:
- decorative gradients everywhere;
- oversized cards for everything;
- ornamental animation;
- generic SaaS gloss.

### Visual language rules
| Topic | Rule |
|---|---|
| Hierarchy | use type, spacing, grouping and state to drive attention |
| Density | learner surfaces calmer; teacher/admin surfaces denser but structured |
| Typography | prioritize reading comfort, multilingual clarity and consistent scale |
| Color | semantic colors for status, restrained accents, strong contrast |
| Cards | use when grouping improves scanability, not as the default for all data |
| Lists/tables | preferred for operational density and comparison |
| Charts | only when trend or comparison cannot be understood faster as text/list |
| Trust signals | explicit states, timestamps, blockers, permissions, audit cues |

### Visual rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| VIS-01 | Premium visual quality comes from structure and state clarity | MUST | Serious products win trust through clarity and predictability | all product surfaces | strong hierarchy, disciplined density, restrained accents | same logic with mobile-specific simplification | contrast and hierarchy aid usability | typography and layout must remain stable across scripts | dashboards, lessons, admin | visual review shows clear hierarchy and state distinction without decorative overload | premium look reduced to glossy decoration | marketing pages may use more expressive treatment outside product workspace |
| VIS-02 | Operational data prefers lists and tables over card saturation | SHOULD | Dense work benefits from comparison and scan speed | teacher, reviewer, admin, search | tables/lists for operational status and compare tasks | lists/priority columns/expandable rows on mobile | table/list semantics improve accessibility | column alignment and mirrored layouts must be validated | queues, dashboards, search results | operational screens remain scannable under load | every record rendered as oversized card | learner discovery may use more cards where browse behavior dominates |
| VIS-03 | Visual density must be role- and task-sensitive | SHOULD | One density model cannot serve both deep reading and operations | dashboards, lessons, authoring, review | multi-pane and dense metadata for expert work where justified | stacked and collapsible but still information-rich | readability and target sizes preserved | spacing and alignment must support mixed scripts | student vs teacher/reviewer surfaces | density changes follow role/task logic, not arbitrary theming | identical visual density across all roles | single-purpose lightweight flows may simplify density |

## 14. Component governance rules

### Component system laws
- all reusable UI must sit on token-based design system primitives;
- every component needs named variants and state model;
- new components require governance review;
- composition rules matter as much as isolated component beauty.

### Component governance matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| COMP-01 | Design system must be token-based and variant-driven | MUST | Token governance is required for scalable consistency | all UI components | desktop variants derive from shared tokens | mobile variants derive from same tokens with responsive rules | shared tokens help maintain contrast and spacing consistency | mirrored spacing/alignment must be token-aware where relevant | all components | component library exposes tokens, variants and states explicitly | screen-by-screen custom styling | none |
| COMP-02 | New components require proof that existing components cannot solve the need | MUST | Unchecked component creation causes fragmentation | design system, frontend, feature teams | compose from existing primitives first | same rule | reusing accessible components reduces risk | reused components already validated for bidi can reduce drift | all screens | proposal for new component documents unmet need, states and reuse analysis | adding bespoke widget for every new screen | highly specialized domain widget may be added with governance approval |
| COMP-03 | Component behavior must stay consistent across surfaces | SHOULD | Users learn systems through repeated interaction patterns | all shared interactions | same triggers, labels, status semantics and keyboard patterns | equivalent touch and mobile behavior | consistency improves predictability for assistive tech users | language/direction changes must not alter semantics | buttons, tabs, drawers, alerts, forms | shared patterns behave the same in learner and teacher contexts unless role requires difference | same component name, different behavior everywhere | role-critical exceptions must be documented explicitly |

### Required component metadata
- component name;
- purpose;
- tokens used;
- variants;
- supported states;
- responsive behavior;
- accessibility requirements;
- RTL/LTR rules;
- known usage constraints.

## 15. Screen inventory and required core surfaces

### Core surfaces
| Surface | Role | Key UX responsibilities | Critical risks | Minimum mandatory blocks |
|---|---|---|---|---|
| Dashboard / Home | learner, teacher, admin | orient, resume, surface next work | visual clutter, passive KPI noise | continue/resume, due items, blockers, recent feedback/status |
| Catalog / Discovery | public, learner | browse, compare, choose | marketing overload, weak faceting | search, filters, structure, program/course summary |
| Program page | learner, buyer, institution | explain structure and commitment | vague hierarchy, hidden workload | overview, structure, outcomes, progress framing |
| Course page | learner, teacher | orient inside course and modules | hidden module structure | module list, course progress, next step, assignments |
| Lesson page | learner | deliver core content and linked actions | unreadable long form, hidden progress | content, outline, progress, context tools, next action |
| Practice page | learner | complete drills/checks/assignments | ambiguous instructions, poor recovery | task prompt, answer controls, status, feedback, retry |
| Review / Feedback surface | learner, teacher, reviewer | show results, comments, decisions | feedback buried or low-trust | status, decision/grade, explanation, next action |
| Progress / Report surface | learner, teacher, admin | show meaningful status over time | decorative analytics | progress by object, due/review, trends, actions |
| Schedule / Calendar surface | learner, teacher | organize time-based commitments | disconnected tasks and dates | upcoming tasks, due dates, links to objects |
| Notifications | all auth roles | pull users back into meaningful work | spam and contextless events | event summary, object link, status, urgency |
| Profile / Settings | all auth roles | preferences, language, privacy, account control | clutter and hidden permissions | account, language, notifications, privacy |
| Search / Filtering surface | all auth roles | find objects and jump into context | poor discoverability | query, filters, result metadata, deep links |
| Saved / Continue Learning surface | learner | immediate continuity | weak resume behavior | recent items, resume point, due practice |
| Teacher surfaces | teacher | authoring, packaging, assignment, readiness | CRUD drift, hidden blockers | draft queue, step state, blockers, review handoff |
| Admin surfaces | admin, ops | scopes, cohorts, permissions, policy | low-trust actions, hidden audit | scope list, policy status, audit-aware controls |

### Screen inventory rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SCR-01 | Every required surface must declare its primary UX duty | MUST | Screens without explicit duty accumulate clutter fast | all screens | headers and layout reflect the primary task | mobile layout preserves the same duty with fewer distractions | helps maintain clear semantics and heading structure | screen identity and labels must remain clear across locales | all core surfaces | each screen spec lists one primary duty and supporting duties | screen that “does everything” | utility dialogs and lightweight settings may be simpler |
| SCR-02 | Each core surface must define mandatory blocks before visual exploration | MUST | Mandatory blocks prevent design drift and missing product responsibilities | dashboards, lessons, practice, admin | mandatory blocks visible in wireframe/content structure | same blocks or mobile equivalents defined | required blocks should include state/error/accessibility considerations | language-specific blocks and labels must be validated | core screens | no core screen moves to implementation without mandatory block list | visual mock with no structural contract | experimental prototypes may omit blocks if clearly non-governing |

## 16. States, feedback and resilience rules

### Required state classes
- loading;
- skeleton;
- empty;
- blocked;
- error;
- retry;
- autosave;
- partial failure;
- stale data;
- optimistic update where appropriate.

### State design laws
- state behavior must be explicit and consistent;
- partial failure must not masquerade as success;
- retry must preserve trust and context;
- system feedback should explain consequence and next step.

### State rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| STATE-01 | Every core surface must define loading, empty and error states | MUST | State gaps destroy trust faster than visual flaws | all core surfaces | explicit placeholders and preserved layout context | compact, touch-safe state views with retry | screen readers must get status updates; focus must move predictably | messages and controls must remain clear in both directions | dashboards, search, lessons, forms | each core screen has documented state variants and acceptance checks | shipping happy path only | static marketing surfaces may have lighter state set |
| STATE-02 | Partial failure must be visible and recoverable | MUST | Serious products often depend on multiple data sources/actions | dashboards, save flows, integrations, analytics | show what succeeded, what failed and what can be retried | same with minimal vertical overload | status messaging must not rely on color only | multilingual status text must be unambiguous | autosave, sync, integrations | user understands partial failure without reading logs | silent partial failure hidden behind success toast | none |
| STATE-03 | Optimistic UI is allowed only when trust remains intact | SHOULD | False certainty is worse than slight delay in education workflows | low-risk mutations, preference changes, annotations | optimistic update with rollback cue for low-risk actions | same on mobile with visible recovery | state changes must remain announced and reversible where needed | language and direction should not break rollback cue clarity | favorites, small edits, annotations | optimistic actions either confirm or roll back clearly | optimistic grading/review/publish | trivial non-critical toggles only |

## 17. Performance and implementation quality rules

### UI quality includes performance
Performance is part of UX quality, not an implementation afterthought.

### Requirements
- strong perceived performance on desktop and mobile;
- controlled screen budgets for heavy surfaces;
- progressive loading of secondary context;
- content stability under async updates;
- low interaction latency for frequent actions;
- resilience on poor network.

### Performance rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PERF-01 | Performance is a release criterion for UI quality | MUST | Slow serious products feel unreliable and punitive | all core product surfaces | dense screens still need predictable response and stability | mobile gets stricter payload and rendering discipline | unstable layouts and delayed controls hurt all users | bidi rendering must not cause reflow chaos under async loading | dashboard, lesson, search, review | core screens meet agreed interaction and stability budgets | “optimized by feeling” with no checks | none |
| PERF-02 | Heavy screens must load progressively by priority | SHOULD | Not all data is equally urgent | dashboards, lessons, analytics, compare views | primary task data loads first, secondary panels later | even stronger prioritization on phone | prevents cognitive overload during loading | prioritized regions must not break mixed-script structure | dashboards, lesson asides, analytics | primary action becomes available before secondary enrichments | full-screen blank wait for every dependency | atomic forms may load all at once if small |
| PERF-03 | Layout stability is mandatory during async updates | SHOULD | Content jumps destroy reading and input confidence | lessons, forms, dashboards, feeds | placeholders reserve space and sticky elements stay stable | same with compact layouts and keyboard-aware behavior | stable focus and reading order are critical | bidi regions must not reflow unpredictably | lessons, forms, tables | user can read/type during async updates without layout jumps | reflow-heavy skeleton replacement | intentionally re-ordered live feeds may differ if disclosed |

## 18. Privacy, trust and serious-product rules

### Trust definition
Trust in educational UI means:
- predictable behavior;
- clear permissions;
- honest progress and status signals;
- understandable consequences of important actions;
- respectful handling of learner data;
- absence of manipulative dark patterns.

### Privacy and trust rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TRUST-01 | Important actions must be auditable and consequence-aware | MUST | Serious platforms need reversible, explainable governance | publish, assign, grade, role changes, policy changes | confirmations and result states explain consequences | same with mobile-safe confirmation patterns | dialogs and confirmations must be accessible and understandable | mixed-language consequence text must remain explicit | review, publish, grading, admin actions | user can tell what changed, for whom, and what happens next | silent destructive actions | low-risk cosmetic changes may not need heavy confirmation |
| TRUST-02 | UI must minimize surprise in permissions and data visibility | MUST | Progress and learning data are sensitive | dashboards, reports, profile, admin, notifications | clear role-based visibility labels and permission boundaries | same in compact settings and report layouts | permission messaging must be perceivable and clear | locale and direction changes must not distort scope language | reports, profile, admin, notifications | users can identify who sees which data or action outcome | hidden sharing/visibility defaults | legally mandated disclosures may add extra wording |
| TRUST-03 | Notifications and nudges must respect serious-product tone | SHOULD | Educational trust erodes under manipulative engagement | notifications, reminders, dashboards | concise, useful, context-linked prompts | same with low-friction dismiss controls | accessible dismissal and announcement behaviour | multilingual prompts must remain neutral and precise | notifications, digests, reminders | reminder copy is actionable and non-manipulative | guilt-based or anxiety-based nudges | critical deadline/legal notices may use stronger urgency |

## 19. Engagement rules without degrading serious UX

### Allowed
- progress bars with meaning;
- reminders tied to work;
- milestone badges/certificates;
- recommendations with explanation;
- motivation loops tied to mastery, continuity and goals.

### Allowed with restrictions
- streak-like continuity markers;
- social proof;
- peer comparison in controlled contexts.

### Undesirable
- heavy cosmetic gamification;
- noisy rewards for micro-actions;
- pressure loops without educational value.

### Prohibited
- leaderboards as default core mechanic;
- manipulative streak-loss pressure;
- dark-pattern urgency.

### Engagement decision table
| Mechanic | Use policy | Reason |
|---|---|---|
| Progress bars | allowed | supports visibility and next step when actionable |
| Reminders | allowed | useful for continuity when respectful |
| Streaks | restricted | can motivate but often distort priorities |
| Badges | restricted | acceptable for meaningful milestones, not noise |
| Recommendations | allowed | strong if contextual and transparent |
| Peer comparison | restricted | risky for serious adult learning tone and privacy |
| Leaderboards | avoid/prohibit | usually misaligned with premium serious UX |

### Engagement rule matrix
| Rule ID | Rule title | Status | Rationale | Applies to | Desktop behavior | Mobile behavior | Accessibility implications | RTL/LTR implications | Related components/screens | QA / acceptance check | Common anti-pattern | Exceptions, if any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ENG-01 | Engagement mechanics must reinforce learning goals, not replace them | MUST | Serious UX should motivate through progress and mastery | dashboards, notifications, progress, profile | status and recommendations point to meaningful work | same with concise mobile presentation | copy and indicators must stay readable and non-overstimulating | multilingual motivation text must remain culturally neutral | dashboard, reminders, progress | every engagement mechanic maps to a learning or continuity rationale | gamification for its own sake | none |
| ENG-02 | Streaks, badges and peer comparison are restricted mechanics | AVOID | They can distort behaviour and degrade premium tone | learner motivation systems | if used, kept secondary and low-pressure | same, with easy dismissal and no blocking | must not rely on flashing or high-pressure cues | text framing must remain neutral across locales | profile, dashboard, reminders | no core flow depends on maintaining a streak or rank | daily streak as central motivator | cohort-based professional programs may use limited milestone recognition |
| ENG-03 | Recommendations must be explainable | SHOULD | Users trust recommendations when they understand why they are shown | dashboards, continue learning, practice, search | show recommendation reason and destination | same in compact form | reasoning text should be announced and understandable | explanation must remain clear in mixed-language UI | continue learning, recommended practice | recommendations state why they appear | opaque AI-like recommendation feed | simple chronological recent items need no explanation |

## 20. Anti-patterns and prohibited solutions

### Anti-pattern matrix
| Anti-pattern | How it looks | Why dangerous | Leads to | Replace with |
|---|---|---|---|---|
| Portal logic inside workspace | post-login experience behaves like marketing/catalog browse | destroys continuity and productivity | low completion, weak orientation | workspace-first auth shell |
| Hidden IA | objects and hierarchy only visible after guessing menus | users cannot form mental model | poor discoverability and routing debt | explicit object-centric hierarchy |
| Weak mobile adaptation | desktop UI merely shrunk to phone | unreadable, unfinishable flows | mobile abandonment | dual-priority mobile patterns |
| Decorative lesson screen | visually rich but weak reading/practice usability | looks premium, works poorly | comprehension loss | readable long-form learning surface |
| Progress hidden in one place only | progress only on lesson footer or only on dashboard | weak continuity | users forget next step | actionable progress across key surfaces |
| Over-cardization | everything rendered as cards | low scan density | dashboard clutter and operational slowness | lists/tables where comparison matters |
| Teacher/admin neglect | learner UI polished, ops surfaces crude | authoring and governance break | product quality ceiling | first-class ops surfaces |
| No design system governance | ad hoc component creation | inconsistent UI and high maintenance | fragmentation | token-based governed system |
| Excessive gamification | streaks, badges and pressure everywhere | undermines serious trust | shallow engagement loops | restrained, meaningful motivation |
| Weak multilingual/RTL handling | bidi bugs, broken punctuation, misaligned forms | content integrity fails | mistrust and readability failure | systemic multilingual design rules |
| Inaccessible custom widgets | rich visuals without keyboard/screen reader model | blocks users and increases risk | expensive rework | governed accessible components |
| Performance by feeling | no budgets or stability discipline | subjective approval hides poor UX | slow unreliable product | explicit performance QA |
| Inconsistent state design | different loading/error logic per screen | low predictability and trust | support burden | shared state rules |

## 21. Rule format and enforcement model

### Canonical rule format
Every governed rule in this standard should use these fields:
- Rule ID
- Rule title
- Status: MUST / SHOULD / MAY / AVOID
- Rationale
- Applies to
- Desktop behavior
- Mobile behavior
- Accessibility implications
- RTL/LTR implications
- Related components/screens
- QA / acceptance check
- Common anti-pattern
- Exceptions, if any

### Status semantics
| Status | Meaning |
|---|---|
| MUST | required for acceptance unless formal exception is approved |
| SHOULD | strong default; deviations require rationale |
| MAY | optional, context-dependent pattern |
| AVOID | normally rejected unless exceptional evidence exists |

### Enforcement model
- Product uses this standard in feature framing and scope definition.
- Design uses it during IA, flow and component review.
- Frontend uses it during implementation planning and component selection.
- QA uses it as acceptance and regression checklist.
- Exceptions require documented rationale, affected surfaces and rollback criteria.

Implementation enforcement artifacts for pilot build:
- `docs/UI_SCREEN_SPECS_PILOT.md`
- `docs/UX_FLOWS_LEARNER.md`
- `docs/UX_FLOWS_TEACHER.md`
- `docs/UX_FLOWS_REVIEWER_ADMIN.md`
- `docs/UI_COMPONENT_SPEC.md`
- `docs/UI_STATE_CONTRACTS.md`
- `docs/DESIGN_TOKENS_STANDARD.md`
- `docs/UI_ACCEPTANCE_CRITERIA_PILOT.md`

## 22. Decision matrix

| Decision | Why recommended | Acceptable alternatives | When alternative is valid | Risk of wrong choice | Confidence |
|---|---|---|---|---|---|
| Workspace-first after login | supports continuity and productivity | lightweight portal hybrid | only for very small content products | fragmented core UX | high |
| Object-centric IA | stabilizes routing, permissions and search | stronger role-centric overlays | when ops model truly dominates object model | navigational drift | high |
| Dual-priority mobile strategy | browser learning happens on phone and desktop | desktop-first with mobile adaptation | only for narrow internal admin tools | broken mobile product | high |
| Long-form lesson readability first | reading is core learning work | media-dominant lesson layouts | when content is inherently short or audiovisual | low comprehension | high |
| Lists/tables for operational work | better scanability and control | cards for browse/discovery | where discovery is primary | dashboard clutter | high |
| Restrained engagement mechanics | preserves serious trust | stronger gamification | only for clearly casual consumer flows | tone and behaviour distortion | high |
| Token-based design system | required for scale and consistency | local pattern libraries | only in very early prototypes | component drift | high |
| Accessibility as baseline | reduces risk and broadens usability | phased uplift | only for throwaway prototypes | expensive rework | high |
| Explicit multilingual/RTL governance | Hebrew-first product requires it | ad hoc localized fixes | never recommended for mainline | broken bidi experience | high |
| Audit-friendly state design | core trust requirement for education | minimalist status UI | only for trivial low-stakes utilities | opaque system behaviour | medium-high |

## 23. Critical unknowns and unresolved questions

### Unknowns not solvable by docs alone
- actual user mix between desktop-heavy and mobile-heavy study;
- preferred learner dashboard density by level and audience;
- teacher/admin workflow frequency and batching needs;
- tolerance for social/peer features in premium serious context;
- relative importance of calendar vs queue-driven task management;
- how much multilingual UI switching users need in-session;
- where phone-based authoring/review is acceptable versus read-only or limited mode.

### Validation needed
- user interviews with learners, teachers and operators;
- usability testing on long-form reading and practice on phone;
- tree testing for IA and navigation labels;
- accessibility review on complex widgets and mixed-script flows;
- analytics validation for continue-learning entrypoints and return-to-context behaviour.

### Assumptions used here
- structured learning is central to product value;
- authenticated users primarily enter through continue/resume or assigned work;
- Hebrew, Russian and English must coexist in UI/content;
- the platform must scale to richer teacher/admin/reviewer operations over time.

## 24. Source and evidence policy

### Evidence rules
- Primary sources preferred: official standards, product guidelines, direct case studies, recognized UX research, accessibility standards.
- Secondary sources may inform synthesis but cannot be sole basis for strong governance rules.
- Visual impressions alone are insufficient evidence.

### Evidence labels
| Label | Meaning |
|---|---|
| strong evidence | supported by primary standards or repeated high-quality research |
| moderate evidence | supported by a mix of primary and secondary sources |
| inference | reasoned synthesis from multiple adjacent findings |
| limited evidence | useful hypothesis with weak direct confirmation |

### Policy
- New rule proposals should cite direct sources where possible.
- If evidence is weak, the rule or note must say so explicitly.
- Research-derived guidance must stay separated from runtime claims.
- Conflicts between evidence and habit should be resolved in design review, not by precedent alone.

### Primary research basis for this standard
- `Подготовка/6. UI правила глубокое исследование gpt.md`
- `Подготовка/6. UI правила глубокое исследование perplexity.md`

These two documents act as strategic and research foundation for this governance standard.

## 25. Maintenance and governance process

### Ownership
- Primary owner: Product Design / UX governance lead
- Co-owners: Product lead, frontend lead, QA lead

### Update triggers
- new module family;
- new screen family;
- new high-reuse component;
- new multilingual or accessibility constraint;
- new operational workspace with distinct authority logic;
- repeated design review conflicts that expose missing guidance.

### Update process
1. Propose change with affected rules and rationale.
2. Identify impacted surfaces, components and QA checks.
3. Document whether change is `MUST`, `SHOULD`, `MAY` or `AVOID`.
4. Record exceptions separately if needed.
5. Sync design system and implementation guidance where relevant.

### Exception process
- Exceptions must be explicit, time-bounded where possible, and tied to named surfaces.
- Exception request must state:
  - why the standard rule cannot be followed;
  - what user risk is introduced;
  - how the risk will be mitigated;
  - when the exception will be revisited.

### Fragmentation prevention rules
- no new reusable component without governance review;
- no new major screen without primary object and state contract;
- no mobile delivery without mobile-specific acceptance checks;
- no multilingual surface without RTL/LTR review;
- no “premium polish” approval before state, trust and accessibility review.

### Maintenance checklist
- [ ] Rule IDs remain stable
- [ ] Status semantics stay consistent
- [ ] Core surface inventory is current
- [ ] Accessibility and multilingual sections remain aligned with current product scope
- [ ] Anti-pattern list reflects recent failures and regressions
- [ ] README discoverability remains accurate
