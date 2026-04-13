# UX Flows — Reviewer and Admin

## Purpose
Этот документ фиксирует pilot-critical governance and minimal admin flows.

## Reviewer Flow 1 — Inbox to Decision
1. Reviewer opens inbox.
2. System shows pending queue with status and priority cues.
3. Reviewer opens one bundle.
4. Reviewer inspects lineage, trust cues and consequence preview.
5. Reviewer takes decision.
6. System reflects decision outcome and audit consequence.

### Acceptance
- reviewer can decide without hunting through unrelated screens;
- consequence is visible before final action.

## Reviewer Flow 2 — Empty Inbox
1. Reviewer opens inbox with no pending items.
2. System shows operationally honest empty state.
3. Empty state is not mistaken for a broken screen.

### Acceptance
- empty inbox behaves like valid system state, not dead UI.

## Reviewer Flow 3 — Incomplete or Stale Context
1. Reviewer opens bundle with stale lineage or incomplete audit context.
2. System highlights blocker/low-trust condition.
3. Reviewer understands why decision is constrained.

### Acceptance
- stale/incomplete conditions are explicit and non-deceptive.

## Admin Flow 1 — Minimal Course/Admin Continuity
1. Course/admin operator opens operational workspace.
2. System shows course/cohort identity, linked packages and operational status.
3. Operator can inspect object relations and operational blockers.
4. Operator can navigate into linked governed object.

### Acceptance
- admin continuity exists without turning pilot into full policy console.

