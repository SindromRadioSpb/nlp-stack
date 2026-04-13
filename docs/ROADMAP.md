# Roadmap — Hebrew-first EdTech Platform

Источник: [global_roadmap.md](../global_roadmap.md). Этот документ добавляет timeline и общий risk register.

## Delivery Tracks
- **Product Spine**
  App shell, service completeness, API truth, review/governance, operational hardening.
- **UI/UX & Workspace Delivery**
  UX architecture, workspace contracts, object-centric navigation, Hebrew-first interaction rules, surface acceptance logic.
- **Hebrew Premium Runtime**
  Hebrew NLP core, document pipeline, evaluation gates, later speech/provider expansion.
- **Parallel Modernization Lab**
  Controlled PoC/prep track for evaluation, retrieval, Docling, OCR and Hebrew runtime pilots without changing current app boundary.

Execution reference for UI/UX track: [UI_UX_EXECUTION_PLAN.md](UI_UX_EXECUTION_PLAN.md).
Implementation-facing blueprint reference: [UI_UX_BLUEPRINT_HEBREW_FIRST.md](UI_UX_BLUEPRINT_HEBREW_FIRST.md).
Execution reference for lab track: [AI_NLP_MODERNIZATION_TRACK.md](AI_NLP_MODERNIZATION_TRACK.md).

Правило roadmap:
- UI/UX не начинается “после frontend”.
- В Iteration 1–2 UI/UX уже должен идти как architecture/contracts/control-plane track.
- После стабилизации control-plane следующий документный слой должен быть blueprint-driven, чтобы implementation не начиналась из narrative notes.
- Реализация surfaces не должна обгонять service/API truth, но и не должна откладываться в туманное будущее.
- Modernization lab не должен выдаваться за текущий mainline runtime horizon.

## Iteration 1 — P0 Foundation Slice
См. [global_roadmap.md](../global_roadmap.md#iteration-1--p0-foundation-slice).
- Дополнение по delivery:
  - runnable shell;
  - API smoke;
  - UX architecture baseline;
  - workspace contracts for Student / Teacher / Reviewer;
  - object-centric navigation and Hebrew-first interaction framing.

## Iteration 2 — P0 Hardening + P1 Pedagogical
См. [global_roadmap.md](../global_roadmap.md#iteration-2--p0-hardening--p1-pedagogical).
- Дополнение по delivery:
  - behavioural API truth tests;
  - learning/SRS loop;
  - operational confidence/provenance surfaces;
  - first P0 workspace implementation readiness.
- Closed pre-Iteration-3 hardening set:
  - multi-role continuity hardening;
  - richer shell depth over current student/teacher/reviewer workspaces;
  - deeper operational trust/provenance depth;
  - behavioural regression completion for cross-role drift;
  - CI-backed merge/quality gate institutionalization.

## Iteration 3 — Institutionalization
См. [global_roadmap.md](../global_roadmap.md#iteration-3--institutionalization).
- Дополнение по delivery:
  - course/cohort/admin operational surfaces;
  - shared library and object-centric navigation expansion;
  - deterministic lexical retrieval baseline + shared search surface;
  - explicit evaluation/evidence preparation slice for current mainline;
  - stronger teacher/methodist workspace maturity.

## Iteration 4 — Hebrew Premium Expansion
См. [global_roadmap.md](../global_roadmap.md#iteration-4--hebrew-premium-expansion).
- Дополнение по delivery:
  - Hebrew-premium interaction enhancements;
  - technical document workflows;
  - quality-gated linguistic surfaces.

## Iteration 5 — Speech / Advanced / Enterprise
См. [global_roadmap.md](../global_roadmap.md#iteration-5--speech--advanced--enterprise).
- Дополнение по delivery:
  - speech surfaces;
  - provider/admin policy surfaces;
  - enterprise operational visibility.

## Timeline (text Gantt)
```text
Month 1-2  | Iteration 1: App shell + FastAPI + smoke + UX architecture/workspace contracts
Month 3-4  | Iteration 2: Learning/SRS + versioning + audit + API truth + first workspace readiness
Month 5-6  | Iteration 3: Course/cohort ops + content library + admin APIs + operational surfaces
Month 7-8  | Iteration 4: Hebrew NLP adapters + document pipeline MVP + full evaluation harness + Hebrew-premium surfaces
Month 9-10 | Iteration 5: Speech + provider router runtime + CI/Docker + enterprise surfaces
```

## Risk Register (global)
| Risk | Severity | Cause | Mitigation |
|---|---|---|---|
| RTL/LTR rendering regressions | HIGH | mixed-direction docs, OCR noise, UI assumptions | bidi ruleset, normalization layer, OCR reading-order gate, regression tests |
| Hebrew morphology errors cascade | HIGH | ambiguity + density + imperfect analyzers | confidence artifacts, review workflow, golden sets, fallback to manual |
| Glossary inconsistency | HIGH | scope conflicts, duplicate terms, partial approvals | precedence policy, provenance UI payload, consistency regression gate |
| Publish trust failure | HIGH | bypassing review/version snapshot | mandatory review gates, artifact_version snapshot, audit trail, tests |
| Scope creep into “real NLP” too early | MED | pressure to “add AI” | strict iteration DoD, fake adapters behind contracts, feature flags |
| DB performance for inbox/list views | MED | N+1 queries, missing indexes | pagination, index plan per query, explain plans, perf tests |
| Privacy/PII exposure | MED/HIGH | provider logs, speech artifacts | retention policy, redaction, environment gating, audit |
| Provider cost runaway | MED | uncontrolled calls | provider router with quotas, per-feature budgets, logging |
