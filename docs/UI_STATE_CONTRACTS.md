# UI State Contracts

## Purpose
Этот документ унифицирует state behavior across pilot screens.

## Canonical State Set
- loading
- skeleton
- empty
- blocked
- error
- retry
- autosave
- partial failure
- stale
- optimistic update

## State Contracts

### Loading
- Use when:
  primary or secondary data is being fetched
- Must show:
  scope of loading
- Must not:
  erase screen identity

### Skeleton
- Use when:
  structure is known and content is pending
- Must preserve:
  layout and orientation

### Empty
- Use when:
  system is working but object/result/work queue is empty
- Must include:
  reason or type of emptiness
- Should include:
  next action if meaningful

### Blocked
- Use when:
  object exists but user cannot proceed for known product reason
- Must include:
  blocker reason
- Must not:
  masquerade as generic error

### Error
- Use when:
  operation failed unexpectedly
- Must include:
  consequence, retry or recovery path

### Retry
- Must exist for:
  recoverable fetch and submit failures

### Autosave
- Must expose:
  saving, saved, failed-to-save

### Partial Failure
- Must distinguish:
  what succeeded and what failed

### Stale
- Use when:
  data or relation is no longer fresh enough for silent trust

### Optimistic Update
- Allowed only for:
  low-risk reversible actions
- Forbidden for:
  review decisions, publish, grading and major lifecycle transitions

## Screen-Level State Matrix
| Screen | Required States |
|---|---|
| Learner Home | loading, empty, blocked package, error, stale |
| Guided Reading | loading, partial load, blocked, stale, error |
| Practice / Review | loading, submit in progress, feedback available, retry, partial failure |
| Teacher Home | loading, empty queue, blocked-heavy queue, error |
| Teacher Package Workspace | loading, autosave, blocked, stale, partial failure, error |
| Reviewer Inbox | loading, empty inbox, stale queue item, error |
| Reviewer Bundle Workspace | loading, blocked decision, incomplete audit, stale relation, error |
| Shared Search | loading, no results, partial results, error |
| Course/Admin Workspace | loading, empty relation, blocked operational dependency, stale, error |

## State Messaging Rules
- state message must explain what happened;
- state message must not overclaim certainty;
- state message must not rely on color alone;
- state message should preserve object identity where possible.

## Related Documents
- `docs/UI_SCREEN_SPECS_PILOT.md`
- `docs/UI_COMPONENT_SPEC.md`
- `docs/UI_ACCEPTANCE_CRITERIA_PILOT.md`

