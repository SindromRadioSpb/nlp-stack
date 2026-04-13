# UX Flows — Teacher

## Purpose
Этот документ фиксирует pilot-critical teacher flows around package operations and review handoff.

## Flow 1 — Open Package Queue
1. Teacher opens teacher home.
2. System shows drafts, blocked packages and review-ready packages.
3. Teacher picks one package by urgency/readiness.
4. System opens package workspace in package context.

### Acceptance
- queue state is operational, not decorative;
- blocked packages are obvious.

## Flow 2 — Resolve Package Readiness
1. Teacher opens package workspace.
2. Teacher sees current package state and blockers.
3. Teacher inspects adaptation/glossary/task readiness.
4. Teacher resolves or acknowledges blockers.
5. System updates readiness state.

### Acceptance
- blockers are explicit and tied to exact package concerns;
- teacher does not need to guess what blocks next step.

## Flow 3 — Publish-Prep / Review Handoff
1. Teacher sees package ready or near-ready state.
2. Teacher reviews final readiness panel.
3. Teacher sends package to reviewer or publish-prep boundary.
4. System reflects new review state and removes silent ambiguity.

### Acceptance
- reviewer handoff is explicit;
- teacher cannot mistake draft for publishable object.

## Flow 4 — Mobile Operational Check
1. Teacher opens teacher home on phone.
2. Teacher sees high-priority blocked/review-ready items.
3. Teacher can inspect blockers and status.
4. Complex editing may be reduced, but blocking state remains visible.

### Acceptance
- mobile does not hide critical package status even if density is reduced.

