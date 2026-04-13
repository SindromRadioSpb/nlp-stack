# UI Component Spec

## Purpose
Этот документ фиксирует reusable component layer для pilot UI.

Он нужен, чтобы:
- не плодить screen-local widgets без системы;
- держать consistent behavior across roles and screens;
- дать frontend и QA единый component contract.

## Component Governance Rules
- reuse first;
- variant-based design only;
- every component has explicit states;
- every component has desktop and mobile behavior;
- every component has accessibility and RTL/LTR notes;
- new component is allowed only if existing inventory cannot solve the problem.

## Core Component Inventory
| Component ID | Name | Purpose |
|---|---|---|
| CMP-01 | App Shell | top-level workspace framing |
| CMP-02 | Workspace Header | object title, state, actions |
| CMP-03 | Primary Navigation | workspace navigation |
| CMP-04 | Context Navigation | within-object navigation |
| CMP-05 | Content Panel | primary content container |
| CMP-06 | Side Panel / Aside | supporting context on desktop |
| CMP-07 | Drawer / Sheet | supporting context on mobile |
| CMP-08 | Tabs / Segmented Control | peer sub-sections |
| CMP-09 | Action Bar | primary/secondary actions |
| CMP-10 | Status Badge / State Chip | lifecycle/trust/status cue |
| CMP-11 | Progress Block | actionable progress display |
| CMP-12 | Queue/List Row | operational list item |
| CMP-13 | Card | grouped summary block |
| CMP-14 | Search Bar + Filters | find/refine object list |
| CMP-15 | Form Field Group | input/validation pattern |
| CMP-16 | Alert / Inline Notice | state and blocker messaging |
| CMP-17 | Feedback Block | answer/decision/result explanation |
| CMP-18 | Empty State Block | honest no-content/no-work messaging |
| CMP-19 | Skeleton / Loading Placeholder | loading continuity |
| CMP-20 | Modal / Confirmation Dialog | high-risk confirmation only |

## Component Specs

### CMP-01 App Shell
- Purpose:
  consistent authenticated workspace framing
- Variants:
  learner, teacher, reviewer, admin
- Required states:
  normal, loading shell, degraded shell
- Desktop:
  top-level nav plus space for side/context rails
- Mobile:
  top-level nav with bottom or compact primary navigation
- Accessibility:
  landmarks required
- RTL/LTR:
  layout must mirror safely where relevant

### CMP-02 Workspace Header
- Purpose:
  identify active object, state and primary next actions
- Must contain:
  object title, parent context, state cue, primary action
- Avoid:
  decorative header banners with low information value

### CMP-03 Primary Navigation
- Purpose:
  move between major workspace destinations
- Constraint:
  navigation count must stay low
- Mobile:
  high-frequency destinations only

### CMP-06 / CMP-07 Side Context Components
- Purpose:
  keep support context available without leaving primary task
- Rule:
  desktop uses aside/side panel; mobile uses drawer/sheet
- Must not:
  become the only location for critical blockers or submit actions

### CMP-08 Tabs / Segmented Control
- Use when:
  switching between peer views of same object
- Do not use when:
  hierarchy or route identity changes

### CMP-10 Status Badge / State Chip
- Purpose:
  expose lifecycle, blocker, trust or state signal
- Required semantics:
  not color-only
- Variants:
  info, warning, blocked, success, stale, low-trust

### CMP-11 Progress Block
- Purpose:
  show meaningful progress with associated next step
- Must include:
  label, meaning, progress signal, linked action or status

### CMP-12 Queue/List Row
- Purpose:
  operational scan unit for teacher/reviewer/admin queues
- Required elements:
  title, object subtype, status, urgency, quick action or destination
- Prefer over cards for:
  dense operational lists

### CMP-13 Card
- Use when:
  grouping and scanability improve
- Avoid when:
  table/list comparison is primary

### CMP-14 Search Bar + Filters
- Purpose:
  object search and refinement
- Required:
  visible query state, applied filters, reset path
- Mobile:
  filters move to sheet

### CMP-15 Form Field Group
- Required:
  label, help/error text, validation state
- Avoid:
  unlabeled compact controls

### CMP-16 Alert / Inline Notice
- Purpose:
  explain blocker, warning, stale or system feedback
- Required:
  severity, message, next step or consequence

### CMP-17 Feedback Block
- Purpose:
  render answer result or decision explanation
- Required:
  outcome, explanation, next step

### CMP-18 Empty State Block
- Purpose:
  honest no-content / no-work / no-result state
- Required:
  explanation and next action where meaningful

### CMP-19 Skeleton / Loading Placeholder
- Purpose:
  preserve layout and orientation during load
- Rule:
  skeleton should map to real structure, not abstract shimmer noise

### CMP-20 Modal / Confirmation Dialog
- Purpose:
  confirm high-risk actions only
- Avoid:
  using modal for ordinary support context

## New Component Introduction Gate
Before introducing a new reusable component, document:
- unmet need;
- why existing components fail;
- required states;
- accessibility behavior;
- RTL/LTR behavior;
- mobile behavior;
- acceptance criteria.

## Related Documents
- `docs/UI_STATE_CONTRACTS.md`
- `docs/DESIGN_TOKENS_STANDARD.md`
- `docs/UI_ACCEPTANCE_CRITERIA_PILOT.md`

