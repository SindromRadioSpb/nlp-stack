# UI/UX Blueprint — Hebrew-first EdTech Platform

## Purpose
`docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md` является implementation-facing handoff layer между:
- execution control plane;
- research-backed product direction;
- будущей UI/UX реализацией.

Документ нужен, чтобы зафиксировать:
- module families;
- role-based workspaces;
- screen inventory;
- state and authority logic;
- P0/P1/P2 priorities;
- epic dependencies;
- integration roadmap.

Этот документ не является:
- runtime status report;
- patch-level coding plan;
- visual design system;
- подтверждением того, что все описанные surfaces уже реализованы.

## Boundary and Reading Rules
Чтобы не смешивать planning layers, документ читается так:
- `README.md`, `docs/ARCHITECTURE.md`, `docs/EPIC_PATCH_REGISTER.md` задают текущий runtime truth.
- `docs/UI_UX_EXECUTION_PLAN.md` задаёт workspace delivery laws, interaction rules и UX acceptance framing.
- `docs/PREMIUM_UI_UX_LANGUAGE_LEARNING_RECOMMENDATIONS.md` и `docs/INTEGRATION_PLAYBOOK_HEBREW_FIRST.md` задают research direction.
- `docs/NLP_PIPELINE_SPEECH_STACK_PREP.md` задаёт code-level prep registry and adapter families for future runtime tracks.
- этот blueprint переводит эти источники в жёсткую implementation-facing структуру.

Если module или screen описан здесь, но не отражён как runtime-backed в execution docs, он должен читаться как blueprint scope, а не как already shipped capability.

Implementation companion docs for pilot build:
- `docs/PILOT_PRODUCT_REQUIREMENTS.md`
- `docs/FRONTEND_IMPLEMENTATION_ARCHITECTURE.md`

Этот blueprint остаётся module/screen-level handoff layer и не заменяет pilot scope lock или frontend execution architecture.

## Canonical Product Objects
Платформа строится не вокруг generic screens и не вокруг AI-chat interaction.
Её canonical object model для UI/UX должен опираться на:
- `LessonPackage` / `ContentPackage`
- `SourceDocument`
- `TextUnit`
- `Token`
- `Lemma`
- `GlossaryEntry`
- `ExerciseSet`
- `Assignment`
- `LearningState`
- `SRSCard`
- `ReviewBundle`
- `ArtifactVersion`
- `AuditEvent`
- `Course`
- `Cohort`

Core rule:
- screen не является source of truth;
- external integration не является source of truth;
- package and related governed objects являются source of truth.

## Runtime Maturity Vocabulary
| Status | Meaning |
|---|---|
| `runtime-backed now` | Surface or module already has runtime-backed baseline in mainline. |
| `pilot blueprint` | Surface/module should shape near-term UI implementation, but is not yet fully runtime-backed. |
| `dependent next` | Valuable next layer whose delivery depends on current active epics and service maturity. |
| `later runtime track` | Future runtime family that should be visible in blueprint, but not treated as current implementation scope. |
| `lab / controlled adapter` | Controlled exploration or adapter family outside active mainline perimeter. |

## Dependency Vocabulary
| Dependency Type | Meaning |
|---|---|
| `depends on EP-005` | Needs stronger learner continuity / SRS semantics. |
| `depends on EP-006` | Needs course/cohort/admin operational breadth. |
| `depends on EP-007` | Needs real Hebrew NLP runtime. |
| `depends on EP-008` | Needs document pipeline runtime. |
| `depends on EP-009` | Needs evaluation and quality-gate maturity. |
| `depends on EP-010` | Needs search/retrieval maturity and explainable context. |
| `depends on EP-011` | Needs speech/provider/policy runtime. |
| `depends on EP-013` | Must remain aligned with workspace architecture and Hebrew-first UX laws. |

## Module Families

### A. Current Core Learning and Governance
| Module Family | Primary Purpose | Current Maturity | Primary Epics |
|---|---|---|---|
| Identity / Role Mode | Resolve actor context and workspace mode | `runtime-backed now` | EP-013 |
| Lesson Package Spine | Hold canonical learning object and lifecycle | `runtime-backed now` | EP-002, EP-013 |
| Guided Reading | Deliver flagship reading experience | `runtime-backed now` | EP-005, EP-013 |
| Linguistic Drilldown | Surface lemma, morphology, niqqud and glossary context | `runtime-backed now` | EP-005, EP-013 |
| Learning / SRS | Maintain repeatable learner loop and next actions | `runtime-backed now` | EP-005 |
| Teacher Authoring Studio | Support import, adaptation, explanation and packaging | `runtime-backed now` | EP-002, EP-013 |
| Reviewer / Governance | Review, compare, approve and audit student-facing content | `runtime-backed now` | EP-004, EP-013 |
| Course / Cohort / Admin | Institutional breadth and operational control | `runtime-backed now` | EP-006, EP-013 |
| Shared Search / Retrieval | Deep-linkable object search and context | `runtime-backed now` | EP-010, EP-013 |
| Evaluation / Evidence Visibility | Show evidence and trust signals without false AI certainty | `runtime-backed now` | EP-009, EP-013 |

### B. Hebrew Runtime and Pipeline
| Module Family | Primary Purpose | Current Maturity | Primary Epics |
|---|---|---|---|
| Hebrew NLP Core | Morphology, lemma, niqqud, ambiguity runtime | `later runtime track` | EP-007 |
| Morphology / Lemma / Niqqud Services | Deeper Hebrew-first language intelligence surfaces | `dependent next` | EP-007, EP-009 |
| Confidence / Source Trace Layer | Distinguish operational trust from deeper linguistic confidence | `pilot blueprint` | EP-009, EP-013 |
| Document Ingestion / OCR / Alignment Pipeline | Turn source documents into learning-ready packages | `later runtime track` | EP-008 |
| Dicta 3.0 / Hebrew Adapter Layer | Future richer Hebrew runtime adapters | `lab / controlled adapter` | EP-007, EP-009 |

### C. Premium Modality Layers
| Module Family | Primary Purpose | Current Maturity | Primary Epics |
|---|---|---|---|
| Interactive Video Workspace | Treat video as structured learning object | `pilot blueprint` | EP-013, EP-010 |
| Audio / Listening Workspace | Controlled listening comprehension flows | `dependent next` | EP-011 |
| Speech / Pronunciation Workspace | Production speech and pronunciation support | `later runtime track` | EP-011 |
| Social Annotation Layer | Shared discussion anchored to package objects | `pilot blueprint` | EP-013, EP-010 |
| Collaborative Board Extension Layer | External collaboration linked back to package truth | `pilot blueprint` | EP-013, EP-006 |

## Role Matrix
| Role | Primary Goal | Primary Modules | Must See | Must Not Own |
|---|---|---|---|---|
| Student | Read, understand, practice, review, continue learning | Guided Reading, Linguistic Drilldown, Learning/SRS, Assignment/Feedback | current package, next action, trust/explanation signals, due review | teacher authoring controls, reviewer decision controls, admin policy |
| Teacher | Import, adapt, explain, package, assign, publish-prep | Teacher Authoring Studio, Course/Cohort, Package Spine | blockers, glossary readiness, assignment intent, learner uptake | reviewer approval authority, hidden vendor configuration |
| Reviewer | Approve, compare, reject, audit, verify trust | Reviewer/Governance, Confidence/Trace, Search/Context | lineage, decision consequence, trust blockers, audit tail | teacher batch authoring, student learning loop clutter |
| Course/Admin | Structure delivery, roles, cohorts, scopes, library | Course/Cohort/Admin, Shared Search, Evaluation Visibility | scope status, role visibility, cohort reach, library reuse | student deep linguistic panels, reviewer decision UX |
| Shared Cross-Role Context | Deep link, search, activity continuity | Search/Retrieval, Context Panel, Notifications | object continuity, role-safe links, evidence hints | generic one-screen-for-all mode |

## Workspace Matrix
| Workspace | Roles | Governing Objects | Primary UI Pattern | Maturity |
|---|---|---|---|---|
| Student Workspace | Student | `LessonPackage`, `TextUnit`, `Token`, `LearningState`, `SRSCard` | three-pane learning environment | `runtime-backed now` |
| Teacher Workspace | Teacher | `SourceDocument`, `LessonPackage`, `GlossaryEntry`, `ExerciseSet`, `Assignment` | five-step studio | `runtime-backed now` |
| Reviewer / QA Workspace | Reviewer | `ReviewBundle`, `ArtifactVersion`, `AuditEvent` | inbox + context + compare + decision | `runtime-backed now` |
| Course/Admin Workspace | Teacher, Admin, Curator | `Course`, `Cohort`, `LessonPackage`, `Assignment` | operational management + library | `runtime-backed now` |
| Shared Search Workspace | All roles | search results + object references | role-safe search + context panel | `runtime-backed now` |
| Hebrew Runtime Workspace Family | Student, Teacher, Reviewer | morphology/niqqud/ambiguity artifacts | drilldown + evidence-rich side panels | `dependent next` |
| Document Pipeline Workspace Family | Teacher, Reviewer | source docs, OCR/alignment units | import/correct/review flow | `later runtime track` |
| Speech Workspace Family | Student, Teacher | audio segments, pronunciation traces | listen/record/review | `later runtime track` |

## Pilot Version Boundary
Pilot version в терминах blueprint включает:
- role-based workspaces как основную IA;
- package-centric content spine;
- guided reading как flagship surface;
- basic linguistic drilldown;
- learner continuity via SRS/review;
- teacher authoring studio baseline;
- reviewer governance baseline;
- course/cohort/admin operational baseline;
- shared search and evaluation visibility baseline.

Pilot version не означает:
- full Hebrew NLP runtime activation;
- full document pipeline runtime activation;
- speech runtime;
- enterprise policy console;
- all external integrations at production scale.

## Screen Inventory

### Student Screens
| Screen | Module | Primary Object | Maturity |
|---|---|---|---|
| Student Home / Continue Learning | Learning / SRS | learner package queue | `runtime-backed now` |
| Guided Reading Workspace | Guided Reading | `LessonPackage` | `runtime-backed now` |
| Linguistic Drilldown Panel | Linguistic Drilldown | `Token` / `Lemma` | `runtime-backed now` |
| SRS / Review Queue | Learning / SRS | `SRSCard` | `runtime-backed now` |
| Assignment / Feedback Surface | Learning / Assignment | `Assignment` | `pilot blueprint` |
| Video Learning Workspace | Interactive Video Workspace | video-linked `LessonPackage` | `pilot blueprint` |
| Listening / Pronunciation Surface | Audio / Speech | audio segment / pronunciation trace | `dependent next` |
| Advanced Hebrew Study Surface | Hebrew Runtime | morphology ambiguity object | `later runtime track` |

### Teacher Screens
| Screen | Module | Primary Object | Maturity |
|---|---|---|---|
| Teacher Home | Teacher Studio | package queue | `runtime-backed now` |
| Import Surface | Teacher Studio | `SourceDocument` | `pilot blueprint` |
| Adapt Surface | Teacher Studio | `LessonPackage` draft | `pilot blueprint` |
| Explain / Glossary Surface | Teacher Studio | `GlossaryEntry` set | `pilot blueprint` |
| Package Assembly Surface | Lesson Package Spine | `LessonPackage` | `pilot blueprint` |
| Publish Readiness Surface | Reviewer / Governance handoff | package publish state | `runtime-backed now` |
| Video Lesson Authoring Surface | Interactive Video Workspace | video package | `pilot blueprint` |
| Document Pipeline Correction Surface | Document Pipeline | OCR/alignment artifact | `later runtime track` |
| Curriculum / Course Design Surface | Course/Cohort/Admin | `Course` | `dependent next` |

### Reviewer Screens
| Screen | Module | Primary Object | Maturity |
|---|---|---|---|
| Reviewer Inbox | Reviewer / Governance | review queue | `runtime-backed now` |
| Bundle Context | Reviewer / Governance | `ReviewBundle` | `runtime-backed now` |
| Version Compare | Reviewer / Governance | `ArtifactVersion` | `pilot blueprint` |
| Decision Surface | Reviewer / Governance | approval/rejection decision | `runtime-backed now` |
| Audit / Provenance Surface | Confidence / Source Trace | `AuditEvent` / trust refs | `runtime-backed now` |
| Hebrew Confidence Review Surface | Hebrew Runtime | linguistic confidence artifact | `dependent next` |
| Document Alignment Review Surface | Document Pipeline | alignment/reconstruction artifact | `later runtime track` |

### Course/Admin Screens
| Screen | Module | Primary Object | Maturity |
|---|---|---|---|
| Course Home | Course/Cohort/Admin | `Course` list | `runtime-backed now` |
| Course Workspace | Course/Cohort/Admin | `Course` | `runtime-backed now` |
| Cohort Workspace | Course/Cohort/Admin | `Cohort` | `runtime-backed now` |
| Shared Library | Course/Cohort/Admin | curated packages | `runtime-backed now` |
| Policy / Role / Scope Surface | Course/Cohort/Admin | roles/scopes | `pilot blueprint` |
| Institutional Delivery Surface | Delivery / Institutional | LTI/classroom target | `pilot blueprint` |

### Shared Screens
| Screen | Module | Primary Object | Maturity |
|---|---|---|---|
| Shared Search | Shared Search / Retrieval | result set | `runtime-backed now` |
| Deep Link Resolver | Shared Search / Navigation | object route | `runtime-backed now` |
| Context Panel | Shared Search / Context | adjacent object state | `runtime-backed now` |
| Activity / Notification Layer | Shared Cross-Role Context | activity/event | `pilot blueprint` |
| Evaluation Evidence View | Evaluation / Evidence | evidence record | `pilot blueprint` |

## Screen State / Authority Matrix
| State | Student | Teacher | Reviewer | Course/Admin | Notes |
|---|---|---|---|---|---|
| `available` | consume and act | edit/package | inspect/decide | structure/assign | baseline state |
| `blocked` | can view reason only | can resolve or escalate | can inspect blocker source | can inspect scope blocker | must be explicit |
| `review_required` | explanatory only | sees publish blocker | primary action state | contextual only | review state must stay visible |
| `publish_blocked` | explanatory only | actionable blocker | contextual consequence | contextual status | teacher cannot silently bypass |
| `stale` | explanation + caution | actionable refresh/handoff | compare and decide | scope warning | freshness must not be hidden |
| `low_trust` | lightweight warning | actionable trust blockers | full trust context | context only | operational trust, not faux-ML confidence |
| `adapter_unavailable` | hidden if irrelevant | visible in integration context | visible in evidence context | visible in delivery context | used for future integrations/runtime families |
| `institution_locked` | usually not shown | visible if delivery constrained | visible if policy constrained | primary state in admin layer | institutional boundary state |
| `not_runtime_active` | only blueprint marker | blueprint marker | blueprint marker | blueprint marker | used in docs, not UI label |

## Prohibited Controls Matrix
| Workspace | Must Not Show |
|---|---|
| Student | reviewer decisions, teacher batch curation, admin policy toggles, raw provider controls |
| Teacher | reviewer approval authority, hidden moderation-only controls, infrastructure provider wiring |
| Reviewer | teacher mass authoring tools, student learning clutter, admin configuration unrelated to review |
| Course/Admin | dense linguistic drilldown as default, reviewer compare UI as primary workflow |
| Shared | generic dashboard replacing role workspaces |

## Lesson Package Lifecycle Blueprint
Canonical object flow:
`Source Asset -> SourceDocument -> LessonPackage Draft -> Adapted Package -> ReviewBundle -> Approved Package -> Assignment/Course Binding -> Learner Reading/Practice -> LearningState/SRS -> Analytics/Evidence`

Rules:
- package remains canonical learning object across roles;
- external integrations attach to package, not replace it;
- review/publish authority gates learner-facing visibility;
- learner events and evidence must be able to point back to package and source lineage.

## Navigation Blueprint
Object-centric navigation flow:
`content -> linguistic -> pedagogical -> assignment -> review -> analytics`

Navigation rules:
- every deep link lands in role-appropriate workspace;
- context panel preserves adjacent object state;
- search should resolve to object and workspace, not to generic page dumps;
- media, text, glossary, review and analytics must remain package-linked.

## P0 / P1 / P2 Module and Screen Table
| Priority | Modules / Surfaces |
|---|---|
| `P0` | Guided Reading, Linguistic Drilldown, Learning/SRS baseline, Teacher Studio baseline, Reviewer Governance baseline, Lesson Package Spine, Course/Cohort/Admin baseline, Shared Search baseline, Evaluation visibility baseline, LTI foundation framing |
| `P1` | Interactive Video Workspace, richer provenance/confidence, Document Pipeline MVP surfaces, Hebrew NLP-assisted analysis surfaces, social annotation baseline, collaborative board extension, speaking/listening entry surfaces, curriculum design deepening |
| `P2` | Dicta 3.0 deeper runtime-dependent surfaces, advanced multimodal document study, pronunciation depth, semi-automated curriculum assembly, Google Classroom richer adapter depth, enterprise/provider policy surfaces |

## Epic Dependency Matrix
| Module / Surface Family | Primary Epics | Dependency Notes |
|---|---|---|
| Guided Reading | EP-005, EP-013 | already runtime-backed; deeper learning continuity still depends on EP-005 maturity |
| Linguistic Drilldown | EP-005, EP-007, EP-013 | baseline runtime-backed, deeper Hebrew intelligence depends on EP-007 |
| Teacher Studio | EP-002, EP-004, EP-013 | current baseline exists; richer import/adapt flows depend on service maturity |
| Reviewer / Governance | EP-004, EP-009, EP-013 | deeper trust/evidence surfaces depend on EP-009 |
| Course/Cohort/Admin | EP-006, EP-013 | baseline exists; deeper institutional operations remain inside EP-006 |
| Shared Search / Retrieval | EP-010, EP-013 | deeper relevance and context depend on EP-010 maturity |
| Document Pipeline Surfaces | EP-008, EP-009, EP-013 | cannot activate as mainline runtime before pipeline and quality gates exist |
| Hebrew NLP Surfaces | EP-007, EP-009, EP-013 | later runtime track; operational trust must not be confused with linguistic confidence |
| Speech / Pronunciation Surfaces | EP-011, EP-009, EP-013 | later runtime track after shell and evidence maturity |
| Integration Extension Layer | EP-006, EP-010, EP-013 | extension logic must respect package truth and role boundaries |

## Integration Roadmap Matrix
| Integration Family | First Modules / Screens | Priority | Cost Class | Source-of-Truth Rule |
|---|---|---|---|---|
| LTI 1.3 | Institutional Delivery Surface, Teacher Publish flows | `P0` | `verified free` | delivery adapter only; package truth remains in-platform |
| xAPI / Caliper | Evaluation Evidence View, institutional telemetry | `P0` | `verified free` | telemetry/export layer, not primary IA |
| YouTube structured asset | Video Learning Workspace, Video Authoring Surface | `P1` | `verified free` / `uncertain / institution-dependent` for Data API scale | external hosting only; transcript and segment truth return in-platform |
| H5P-inspired interaction model | Video Learning Workspace, micro-check overlays | `P1` | `verified free` for core/open path, `verified paid/licensed` for H5P.com | interaction grammar may be borrowed; package truth remains internal |
| Social annotation baseline | Guided Reading, Video Learning, Shared Context | `P1` | `verified freemium` or native-first | annotations must attach to package-linked objects |
| Padlet collaborative extension | Collaborative Board Extension Layer | `P1` | `verified freemium` / `verified paid/licensed` for school rollout | extension layer only; never package storage |
| Google Classroom adapter | Institutional Delivery Surface | `P2` | `uncertain / institution-dependent` / `verified paid/licensed` for richer add-ons | adapter only; not pedagogical truth layer |

## Future Hebrew Runtime Surface Family
These surfaces belong in the blueprint, but not in current runtime claims:
- morphology confidence review panels;
- niqqud ambiguity exploration;
- Hebrew-specific explanation layers tied to reviewed analyses;
- technical Hebrew workbench;
- richer source-trace over Hebrew runtime outputs.

Rule:
- operational trust markers already exist;
- future Hebrew NLP confidence must remain a separate layer and must not be backfilled as if already active.

## Document Pipeline Surface Family
Future surfaces:
- document import inbox;
- OCR/alignment correction;
- reading-order verification;
- segment reconciliation;
- source-to-package review surface.

Dependencies:
- EP-008 document pipeline runtime;
- EP-009 quality gates;
- reviewer and teacher workflows for human-in-the-loop correction.

## Speech and Listening Surface Family
Future surfaces:
- listening workspace with aligned transcript;
- pronunciation replay/record loop;
- speaking review workflow;
- teacher pronunciation assignment setup;
- provider-policy aware speech surface.

Dependencies:
- EP-011;
- evidence and provider governance maturity;
- no premature expansion before reading/document core is stable.

## Dicta 3.0 / Adapter Strategy
Dicta 3.0 and similar Hebrew runtime adapters should appear in the blueprint as adapter strategy, not as current app baseline.

Rules:
- adapter surfaces must declare dependency on EP-007 and EP-009;
- adapter-specific UI cannot define core package truth;
- reviewed human-readable trace must remain available;
- if adapter unavailable, the system should degrade to governed fallback rather than silent failure.

Current prep-layer note:
- adapter contracts and prep-only skeletons now exist in repo;
- this reduces future UI drift;
- it still does not move Dicta 3.0 or similar Hebrew runtime families into active mainline runtime.

## Explicit Anti-Patterns
- one universal screen for all roles
- AI-chat-first IA
- autonomous AI publishing
- bare YouTube embed without learning layer
- Padlet as course storage or review queue
- speaking-first before reading/morphology/document core is stable
- LLM-only handling for Hebrew morphology, niqqud and document parsing
- external integration defining pedagogical truth
- blueprint language that overstates runtime maturity
- premium polish before authority/state/governance clarity
