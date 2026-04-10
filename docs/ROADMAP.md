# Roadmap — Hebrew-first EdTech Platform

Источник: [global_roadmap.md](../global_roadmap.md). Этот документ добавляет timeline и общий risk register.

## Iteration 1 — P0 Foundation Slice
См. [global_roadmap.md](../global_roadmap.md#iteration-1--p0-foundation-slice).

## Iteration 2 — P0 Hardening + P1 Pedagogical
См. [global_roadmap.md](../global_roadmap.md#iteration-2--p0-hardening--p1-pedagogical).

## Iteration 3 — Institutionalization
См. [global_roadmap.md](../global_roadmap.md#iteration-3--institutionalization).

## Iteration 4 — Hebrew Premium Expansion
См. [global_roadmap.md](../global_roadmap.md#iteration-4--hebrew-premium-expansion).

## Iteration 5 — Speech / Advanced / Enterprise
См. [global_roadmap.md](../global_roadmap.md#iteration-5--speech--advanced--enterprise).

## Timeline (text Gantt)
```text
Month 1-2  | Iteration 1: App layer + FastAPI + auth + DB wiring + smoke
Month 3-4  | Iteration 2: Learning/SRS + versioning + audit + regression gates hardening
Month 5-6  | Iteration 3: Course/cohort ops + content library + admin APIs + performance/indexes
Month 7-8  | Iteration 4: Hebrew NLP adapters + document pipeline MVP + evaluation harness
Month 9-10 | Iteration 5: Speech + provider router runtime + CI/Docker + observability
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

