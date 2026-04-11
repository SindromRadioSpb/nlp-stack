# Manual QA Fixtures — Deterministic Role-Based Workspace Verification

## Purpose
`docs/MANUAL_QA_FIXTURES.md` фиксирует repeatable manual QA baseline для текущего execution horizon.

Документ нужен, чтобы:
- student/teacher/reviewer scenarios можно было проверить в любой момент после reset/reseed;
- manual QA не зависел от случайных локальных данных;
- same entities использовались для smoke/demo/manual verification;
- merge ritual имел детерминированный ручной acceptance path, а не “открой что-нибудь и посмотри”.

## Canonical Command
PowerShell only:

```powershell
.\scripts\seed_workspace_manual_qa.ps1
```

Скрипт делает reset-first workflow для SQLite dev baseline, затем:
1. прогоняет `python -m alembic upgrade head`;
2. создаёт deterministic domain entities;
3. печатает canonical routes для ручной проверки.

## Seeded Identity / Role Contexts
| Role | Actor ID | Route entry |
|---|---|---|
| Student | `learner-manualqa` | `/workspace/student/learner-manualqa` |
| Teacher | `teacher-manualqa` | `/workspace/teacher/teacher-manualqa` |
| Reviewer | `reviewer-manualqa` | `/workspace/reviewer/reviewer-manualqa` |
| Reviewer (empty inbox) | `reviewer-empty-manualqa` | `/workspace/reviewer/reviewer-empty-manualqa` |

## Seeded Scenarios
| Scenario | Entity | Expected use |
|---|---|---|
| Student package available | `pkg-manualqa-available` | Проверка student reading workspace + SRS continuity |
| Student package not published | `pkg-manualqa-draft` | Проверка honest unavailable state |
| Student package review blocked | `pkg-manualqa-review-blocked` | Проверка review-blocked learner state |
| Teacher package with publish blockers | `pkg-manualqa-blockers` | Проверка publish blockers и glossary readiness |
| Teacher package ready to publish | `pkg-manualqa-ready` | Проверка ready-state без blockers |
| Reviewer empty inbox | `reviewer-empty-manualqa` | Проверка operational empty state |
| Reviewer bundle pending decision | `rb-manualqa-pending-review` | Проверка review inbox + decision preconditions |
| Stale version relation | `rb-manualqa-stale` / `pkg-manualqa-stale` | Проверка stale dependency / lagging review lineage |
| Incomplete audit / provenance | `rb-manualqa-incomplete-audit` | Проверка incomplete audit warning |
| Learner activity / feedback loop | `pkg-manualqa-available` | Проверка teacher uptake summary и student continuity |

## Manual QA Routes
### Student
- Home:
  `http://127.0.0.1:8000/workspace/student/learner-manualqa`
- Available package:
  `http://127.0.0.1:8000/workspace/student/learner-manualqa/readings/pkg-manualqa-available`
- Not published package:
  `http://127.0.0.1:8000/workspace/student/learner-manualqa/readings/pkg-manualqa-draft`
- Review blocked package:
  `http://127.0.0.1:8000/workspace/student/learner-manualqa/readings/pkg-manualqa-review-blocked`

### Teacher
- Home:
  `http://127.0.0.1:8000/workspace/teacher/teacher-manualqa`
- Package with blockers:
  `http://127.0.0.1:8000/workspace/teacher/teacher-manualqa/packages/pkg-manualqa-blockers`
- Ready-to-publish package:
  `http://127.0.0.1:8000/workspace/teacher/teacher-manualqa/packages/pkg-manualqa-ready`

### Reviewer
- Home:
  `http://127.0.0.1:8000/workspace/reviewer/reviewer-manualqa`
- Empty inbox:
  `http://127.0.0.1:8000/workspace/reviewer/reviewer-empty-manualqa`
- Pending bundle:
  `http://127.0.0.1:8000/workspace/reviewer/reviewer-manualqa/bundles/rb-manualqa-pending-review`
- Stale relation bundle:
  `http://127.0.0.1:8000/workspace/reviewer/reviewer-manualqa/bundles/rb-manualqa-stale`
- Incomplete audit bundle:
  `http://127.0.0.1:8000/workspace/reviewer/reviewer-manualqa/bundles/rb-manualqa-incomplete-audit`

## What Must Be Visible
### Student checks
- available package shows split-view, SRS queue and trust context;
- not published package clearly says publish is missing;
- review blocked package clearly says learner visibility is blocked by review;
- trace id is visible in workspace header.

### Teacher checks
- blockers package shows explicit publish blockers;
- ready package shows no blockers and clearer next action;
- operational side panel shows publish readiness, assignment reach and learner uptake;
- provenance/confidence panels are visible without reviewer-only controls.

### Reviewer checks
- empty inbox is an operational signal, not a blank page;
- pending bundle shows decision preconditions and consequence preview;
- stale bundle shows lagging review/version warning;
- incomplete audit bundle shows missing audit evidence warning;
- reviewer shell never exposes teacher authoring controls.

## Reset / Reseed Workflow
Recommended local workflow:

```powershell
.\scripts\seed_workspace_manual_qa.ps1
uvicorn app.main:app --reload
```

Для полного quality gate:

```powershell
.\scripts\quality_gate.ps1
```

## Relationship to Patch Series
- `PATCH-048` hardens surface honesty, which these fixtures verify manually.
- `PATCH-049` enriches operational side panels, which these fixtures expose.
- `PATCH-050` adds provenance/confidence runtime slice, which these fixtures display.
- `PATCH-054` and `PATCH-055` rely on these deterministic entities as evidence baseline.
- `PATCH-056` keeps this document tied to current execution and merge ritual.

## Ongoing Rule
Manual QA fixtures являются частью execution baseline, а не optional helper.

Если меняется:
- workspace route structure;
- role identities;
- publish/review/trust semantics;
- quality gate;

то этот документ и `scripts/seed_workspace_manual_qa.ps1` должны обновляться вместе.
