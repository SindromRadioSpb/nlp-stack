# Frontend Implementation Architecture

## Purpose
Этот документ фиксирует frontend execution model для UI pilot.

Его задача:
- убрать ambiguity вокруг frontend stack and delivery model;
- зафиксировать architectural constraints before UI buildout;
- дать design/frontend/QA одну implementation boundary.

Документ не является:
- design system spec;
- screen-spec каталогом;
- final future-state architecture for every later runtime family.

## Confirmed Current Baseline
Current runtime already uses:
- FastAPI application shell
- server-rendered workspace routes
- Jinja2 template rendering
- JSON API boundary for domain/services

Confirmed code-level entrypoints:
- `app/presentation/student_workspace.py`
- `app/presentation/teacher_workspace.py`
- `app/presentation/reviewer_workspace.py`
- `app/presentation/course_admin_workspace.py`
- `app/presentation/shared_search.py`
- `app/app_factory.py`

## Pilot Frontend Architecture Decision
Pilot UI should be built as:
- server-rendered first;
- progressively enhanced;
- object-centric;
- deep-link safe;
- mobile-capable from the start.

### Canonical Model
- Primary routing: server-side
- Primary shell rendering: Jinja2 templates
- Primary source of truth for domain state: backend services/API
- Client-side responsibility: progressive enhancement, interaction polish, local ephemeral UI state

## What Pilot Frontend Is Not
- not a full SPA rewrite
- not a client-owned routing system
- not a frontend that duplicates backend object state
- not a JS-heavy dashboard shell before stable screen contracts exist

## Rendering Strategy

### SSR-First
Every pilot-critical route must render a usable initial HTML response.

Why:
- deep links remain stable;
- runtime truth stays close to current architecture;
- auth/role/object boundaries remain explicit;
- page works without depending on large client bootstrap.

### Progressive Enhancement
Enhancement is added for:
- drawers/sheets/tabs/panels
- in-place interactions
- async refresh of secondary blocks
- autosave and optimistic low-risk UI
- responsive behavior improvements

Rule:
- enhancement may improve, but must not become the only way to reach the critical path.

## Routing Model

### Server Routing Owns Canonical URLs
Canonical URLs stay server-owned and object-centric.

### Client Routing Policy
For pilot:
- no SPA router as primary navigation model;
- no shadow routing layer that invents alternative screen identity;
- client-side state transitions may happen inside a rendered screen, but object URL remains canonical.

## State Ownership Model

### Backend-Owned State
The backend owns:
- canonical object state
- permissions and role boundaries
- progress state
- review/publish state
- lifecycle/trust state

### Frontend-Owned State
The frontend may own only ephemeral UI state:
- panel open/closed
- selected tab or segment
- temporary draft input before save
- viewport-specific arrangement
- client-side filter and sort presentation state where server truth is unaffected

Rule:
- frontend must not invent shadow domain state.

## Data Fetching Model

### Initial Load
- route returns server-rendered HTML with essential object context

### Follow-up Fetches
- JSON endpoints are used for:
  - secondary panels
  - refreshable status blocks
  - lightweight action confirmations
  - autosave/update flows

### Fetching Constraints
- do not fetch entire screen state on every interaction;
- do not build a client-side aggregate store for the whole product;
- prefer screen-local fetch boundaries;
- every async fetch must map to explicit UI state contract.

## Frontend Module Boundaries

### Required Layers
- layout shell
- screen modules
- shared components
- state helpers
- i18n/rtl helpers
- accessibility helpers

### Allowed Scope
Screen modules may coordinate:
- screen-local enhancement
- local interactions
- panel/drawer logic
- form submission behavior
- local loading/error handling

They must not:
- reimplement domain workflow logic;
- duplicate permission logic;
- become a hidden app-wide state container.

## Responsive Strategy

### Dual-Priority Policy
Desktop and mobile web are equal delivery contours.

### Layout Policy
- desktop may use multi-pane layouts
- mobile may restructure, not merely compress
- mobile-specific drawers/sheets/stacked flows are expected
- screen specs must define both desktop and mobile behavior

## i18n / RTL Strategy

### Core Rules
- layout uses CSS logical properties and direction-aware primitives
- `dir` is treated as structural state
- mixed-script content is expected in core surfaces
- UI locale and content language are modeled separately

### Non-Negotiables
- no late RTL patching
- no Latin-placeholder-only approval
- no component considered complete without mixed-content check

## Styling Strategy

### Pilot Rule
Pilot styling must be token-based and component-driven.

This means:
- color, spacing, typography, radii, elevation and motion must come from tokens;
- screen-specific CSS should be minimized;
- component styling should be reusable and variant-based.

Detailed token definitions belong to:
- `docs/DESIGN_TOKENS_STANDARD.md`

## Component Strategy

### Reuse-First
No screen may build ad hoc UI primitives if an existing component can cover the need with a documented variant.

### New Component Rule
New reusable component requires:
- purpose
- state model
- responsive behavior
- accessibility behavior
- RTL/LTR behavior
- acceptance criteria

Detailed component rules belong to:
- `docs/UI_COMPONENT_SPEC.md`

## State Strategy

Every screen enhancement must obey a shared state contract for:
- loading
- empty
- blocked
- error
- retry
- autosave
- partial failure
- stale data

Detailed state rules belong to:
- `docs/UI_STATE_CONTRACTS.md`

## Accessibility Strategy
- SSR output must be semantically useful before enhancement
- client enhancement must preserve keyboard and screen-reader usability
- custom widgets require explicit semantics
- mobile interaction improvements must not break accessibility baseline

## Performance Strategy
- SSR keeps first usable render stable
- enhancement should load by priority
- heavy secondary UI should be deferred
- no JS-heavy app shell before screen-level value exists

## Pilot Stack Guidance

### Fixed
- FastAPI routes remain canonical route boundary
- Jinja2 remains canonical initial render mechanism
- backend remains owner of object/lifecycle state

### Allowed
- small progressive enhancement layer in browser
- page-local modules
- token-driven CSS architecture
- lightweight client utilities for interaction quality

### Not Allowed in Pilot by Default
- full SPA rewrite
- frontend-owned domain store
- duplicated route hierarchy in browser
- visual-only redesign detached from current object/runtime model

## Implementation Readiness Checks
Before screen build starts, the following must exist:
- pilot scope locked
- screen specs written
- role flows written
- state contracts written
- component rules written
- tokens defined
- acceptance criteria written

## Related Documents
- `docs/PILOT_PRODUCT_REQUIREMENTS.md`
- `docs/UI_SCREEN_SPECS_PILOT.md`
- `docs/UI_COMPONENT_SPEC.md`
- `docs/UI_STATE_CONTRACTS.md`
- `docs/DESIGN_TOKENS_STANDARD.md`
- `docs/UI_ACCEPTANCE_CRITERIA_PILOT.md`
