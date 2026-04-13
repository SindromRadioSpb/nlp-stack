# UI Screen Specs — Pilot

## Purpose
Этот документ переводит pilot boundary в buildable screen-level form.

Для каждого pilot screen здесь фиксируются:
- purpose
- role
- primary object
- mandatory blocks
- actions
- permissions
- states
- desktop behavior
- mobile behavior
- dependencies

Документ не заменяет:
- `docs/PILOT_PRODUCT_REQUIREMENTS.md`
- `docs/FRONTEND_IMPLEMENTATION_ARCHITECTURE.md`
- `docs/UI_GOVERNANCE_STANDARD_PREMIUM_PLATFORM.md`

## Pilot Screen Inventory
| Screen ID | Screen Name | Primary Role | Primary Object |
|---|---|---|---|
| SCR-LEARN-01 | Learner Home / Continue Learning | Learner | learner work queue |
| SCR-LEARN-02 | Guided Reading Workspace | Learner | `LessonPackage` |
| SCR-LEARN-03 | Practice / Review Surface | Learner | `Assignment` / `SRSCard` |
| SCR-TEACH-01 | Teacher Home | Teacher | package work queue |
| SCR-TEACH-02 | Teacher Package Workspace | Teacher | `LessonPackage` |
| SCR-REV-01 | Reviewer Home / Inbox | Reviewer | review queue |
| SCR-REV-02 | Reviewer Bundle Workspace | Reviewer | `ReviewBundle` |
| SCR-SHARED-01 | Shared Search Surface | Shared | search result set |
| SCR-ADMIN-01 | Course/Admin Operational Workspace | Course/Admin | `Course` / `Cohort` |

## SCR-LEARN-01 — Learner Home / Continue Learning
- Purpose:
  orient learner, expose next action, preserve return-to-context
- Primary role:
  learner
- Primary object:
  learner queue across current package, due review and recent feedback
- Mandatory blocks:
  - continue learning
  - due review/practice
  - recent feedback
  - current course/package progress
  - search entrypoint
- Core actions:
  - resume package
  - open due review item
  - open recent feedback
  - jump to search
- Permissions:
  - learner-only operational view
  - no teacher/reviewer/admin controls
- Required states:
  - loading
  - empty queue
  - blocked package
  - stale recommendation
  - error with retry
- Desktop behavior:
  top-priority two-column or mixed list/dashboard layout with visible continue CTA
- Mobile behavior:
  single-column priority stack with continue CTA and due work above all else
- Dependencies:
  `SCR-LEARN-02`, `SCR-LEARN-03`, shared search

## SCR-LEARN-02 — Guided Reading Workspace
- Purpose:
  deliver the core learning surface for reading, understanding and context-preserving drilldown
- Primary role:
  learner
- Primary object:
  `LessonPackage`
- Mandatory blocks:
  - lesson header with object identity and state
  - content pane
  - outline or unit navigation
  - linguistic drilldown region
  - action region for next step / quick review
  - progress visibility
  - trust/state cues
- Core actions:
  - open text unit
  - inspect token/lemma context
  - open glossary/help context
  - move to next section
  - open linked practice/review
- Permissions:
  learner-only consumption and lightweight note/action controls
- Required states:
  - available
  - not published
  - review blocked
  - stale
  - partial load
  - error
- Desktop behavior:
  multi-pane layout; content stays primary, side context stays persistent
- Mobile behavior:
  single primary content column plus drawers/sheets for drilldown and actions
- Dependencies:
  `SCR-LEARN-03`, shared search, learner home

## SCR-LEARN-03 — Practice / Review Surface
- Purpose:
  handle due practice, assignment review and answer-feedback loop without losing context
- Primary role:
  learner
- Primary object:
  `Assignment` or `SRSCard`
- Mandatory blocks:
  - task prompt
  - answer interaction region
  - submission/status block
  - feedback/retry block
  - return-to-context action
- Core actions:
  - answer
  - submit
  - review feedback
  - retry where allowed
  - return to linked lesson/package
- Permissions:
  learner answer/review only
- Required states:
  - due
  - in progress
  - submitted
  - feedback available
  - retry available
  - submission error / partial failure
- Desktop behavior:
  prompt and feedback can coexist in wider layout
- Mobile behavior:
  stacked interaction flow with sticky primary submit action where needed
- Dependencies:
  guided reading workspace, learner home

## SCR-TEACH-01 — Teacher Home
- Purpose:
  give teacher an operational entrypoint into package work, blockers and review-prep
- Primary role:
  teacher
- Primary object:
  package queue
- Mandatory blocks:
  - draft/in-review/blocked groupings
  - publish blocker summary
  - recently changed packages
  - review handoff queue
  - minimal learner uptake signal
- Core actions:
  - open package workspace
  - filter by state
  - jump to blocked package
  - jump to ready-for-review package
- Permissions:
  teacher operational actions only
- Required states:
  - no packages
  - blocked-heavy queue
  - review waiting
  - error/retry
- Desktop behavior:
  denser operational list-heavy layout
- Mobile behavior:
  prioritized list groups with collapsible sections
- Dependencies:
  `SCR-TEACH-02`, reviewer handoff path

## SCR-TEACH-02 — Teacher Package Workspace
- Purpose:
  support package-level authoring, readiness review and publish-prep inside one operational surface
- Primary role:
  teacher
- Primary object:
  `LessonPackage`
- Mandatory blocks:
  - package identity and state
  - content/adaptation region
  - glossary/explanation region
  - tasks or exercise readiness region
  - blocker/readiness panel
  - reviewer handoff action
- Core actions:
  - edit/adapt package content
  - inspect glossary readiness
  - inspect task readiness
  - resolve blockers
  - send to review / prepare for publish
- Permissions:
  teacher content/package actions only; no reviewer decision controls
- Required states:
  - draft
  - blocked
  - ready for review
  - in review
  - stale relation
  - save/autosave error
- Desktop behavior:
  multi-panel authoring workspace
- Mobile behavior:
  stacked sections with explicit mode switching; no hidden critical blockers
- Dependencies:
  teacher home, reviewer workspace

## SCR-REV-01 — Reviewer Home / Inbox
- Purpose:
  expose pending review work as a queue with visible priority and context
- Primary role:
  reviewer
- Primary object:
  review queue
- Mandatory blocks:
  - pending items
  - severity / status / assignee signals
  - recent decisions
  - empty-operational message
- Core actions:
  - open bundle
  - filter queue
  - inspect recent decision
- Permissions:
  reviewer queue operations only
- Required states:
  - pending queue
  - empty inbox
  - stale queue item
  - error/retry
- Desktop behavior:
  list + preview friendly layout
- Mobile behavior:
  stacked queue with compact metadata and direct bundle entry
- Dependencies:
  `SCR-REV-02`

## SCR-REV-02 — Reviewer Bundle Workspace
- Purpose:
  support review decision with enough lineage, blocker and consequence context
- Primary role:
  reviewer
- Primary object:
  `ReviewBundle`
- Mandatory blocks:
  - bundle identity/state
  - version lineage
  - package/bundle context
  - trust/provenance cues
  - decision preconditions
  - consequence preview
  - audit tail summary
- Core actions:
  - approve
  - reject/request changes
  - inspect lineage
  - inspect consequence
- Permissions:
  reviewer decision authority only
- Required states:
  - pending decision
  - incomplete audit context
  - stale version relation
  - blocked decision
  - decision error
- Desktop behavior:
  compare/context/consequence can coexist
- Mobile behavior:
  decision path remains linear with expandable evidence blocks
- Dependencies:
  reviewer inbox, teacher package workspace

## SCR-SHARED-01 — Shared Search Surface
- Purpose:
  let users find governed objects and jump into correct workspace context
- Primary role:
  shared
- Primary object:
  search result set
- Mandatory blocks:
  - query input
  - filters
  - result list
  - result metadata
  - deep-link target info
  - context panel
- Core actions:
  - search
  - filter
  - open result in correct workspace
- Permissions:
  results must remain role-safe
- Required states:
  - no results
  - loading
  - partial results
  - retrieval error
- Desktop behavior:
  result list + context panel
- Mobile behavior:
  result list first, context in sheet/drawer
- Dependencies:
  learner, teacher, reviewer, admin surfaces

## SCR-ADMIN-01 — Course/Admin Operational Workspace
- Purpose:
  preserve minimal operational coherence for course/cohort/admin tasks inside pilot
- Primary role:
  course/admin operator
- Primary object:
  `Course` or `Cohort`
- Mandatory blocks:
  - course/cohort identity
  - package assignment relation
  - operational status
  - role/scope visibility
  - learner reach summary
- Core actions:
  - inspect course/cohort state
  - inspect assignment relation
  - open linked package or cohort object
- Permissions:
  admin/course operations only
- Required states:
  - no assigned packages
  - blocked operational dependency
  - stale data
  - error/retry
- Desktop behavior:
  denser structured operational layout
- Mobile behavior:
  reduced but readable operational stack; no hidden blocking status
- Dependencies:
  shared search, teacher/reviewer object continuity

## Cross-Screen Rules
- every screen must define desktop and mobile behavior before implementation;
- every screen must declare explicit blocked/error/empty semantics;
- every screen must have a primary object;
- no screen may hide critical role authority boundaries;
- no screen may depend on future Hebrew NLP/document/speech runtime to be minimally usable in pilot.

