# Gap Analysis — Current vs Target

Источник полного технического отчёта: [gap_analysis.md](../gap_analysis.md).

## Status Update (2026-04-11)
- PROMPT 6 завершён: ORM relationships реализованы в `infra/db/models/*`.
- PROMPT 7 завершён: async repositories + concrete `SQLAlchemyUnitOfWork` реализованы.
- Добавлены поведенческие async integration tests на SQLite (`aiosqlite`): `tests/integration/test_uow_repositories_async.py`.
- Верификация: `python -m pytest -q tests/integration/test_uow_repositories_async.py` → `4 passed`.
- PROMPT 8 реализован: Alembic baseline, `app/config.py`, DI container, FastAPI app factory, `app/main.py`, shared dependencies/middleware и API integration smoke.
- Верификация: `python -m pytest -q tests/integration/test_api_smoke.py` + runtime import `from app.main import app`.
- UI/UX execution layer оформлен как отдельный control-plane track: `docs/UI_UX_EXECUTION_PLAN.md` + обновлённый `docs/EPIC_PATCH_REGISTER.md` фиксируют workspace delivery, object-centric navigation и Hebrew-first interaction rules как delivery concern текущей фазы.
- Усилен course operational baseline: lifecycle transitions (`draft -> active -> archived`), owner-governed status updates и behavioural API coverage для course status/filter logic.
- Добавлен `learning_state` orchestration baseline: service-level progress validation, event logging и API endpoints для progress/state/events.
- Добавлен `analytics` baseline как event-driven operational слой поверх `learning_event`/`learning_state` с authoritative metric set без dashboard scope.
- Закрыты API/gov trust patches: behavioural matrix для readings/packages/glossary + review/publish invariants + audit trail coverage.
- Закрыт performance groundwork (`PATCH-031`): hotspot-карта для inbox/list/history workloads, targeted indexes и deterministic ordering для list-запросов.
- Зафиксирована migration discipline: явный local workflow `reset/stamp/rebuild` в PowerShell для SQLite + Alembic.

## Summary (layer-by-layer)
Текущее baseline даёт уже не только “data spine”, но и runnable application shell:
- Application Layer (config/DI/bootstrap/use-case orchestration) — минимально runnable.
- API Layer (FastAPI routes/auth skeleton/middleware) — минимально runnable и покрыт smoke.
- UI/UX execution/control plane — теперь ведётся как отдельный delivery track; Student Reading Workspace, Teacher Authoring Workspace и Reviewer/Governance Workspace уже реализованы как production shells, дальше остаётся multi-role hardening и richer premium depth.
- NLP/AI adapters и document pipeline runtime — по-прежнему отсутствуют.

Это больше не блокирует системный запуск приложения, но всё ещё ограничивает продуктовую полноту Iteration 1, глубину Hebrew-first сценариев и зрелость workspace delivery.

Planning note:
- **Strategic level:** service completeness остаётся незавершённым направлением до закрытия полного EP-002/EP-005 scope.
- **Immediate execution level:** reviewer/governance shell expansion закрыт; следующий фокус смещён на multi-role service completeness hardening и затем на richer surface depth.

## Layer Readiness (from report)
| Layer | Readiness | Notes |
|---|---:|---|
| SQL migrations | 90–95% | Alembic baseline есть, но нужна дальнейшая дисциплина миграций и bootstrap-проверок |
| Domain entities/policies | 68–84% | есть модель и тесты политик |
| DTO/contracts | 72–88% | покрывают core контуры, но runtime adapters отсутствуют |
| Services | 84–90% | core content/glossary/review/assignment/course/learning/analytics runtime усилен, базовый perf/index слой закрыт; SRS queue baseline добавлен, дальнейший policy hardening и richer shells остаются неполными |
| ORM/repositories/UoW | 84–92% | relationships + async repositories + concrete UoW + integration tests |
| Application/API | 55–68% | runnable baseline есть, но coverage пока smoke-level и service layer ещё не полный |
| UI/UX execution/control plane | 70–78% | governing logic сильная, student/teacher/reviewer production surfaces уже запущены; дальше нужны multi-role hardening и richer premium surfaces |
| NLP/AI/document pipeline | 0–5% | полностью отсутствуют |

## Priority Matrix
| Priority | Work item | Why now |
|---|---|---|
| Urgent | Service completeness (`learning_state`, `analytics`, deeper orchestration) | runnable shell уже есть, следующий реальный риск теперь в неполном application layer |
| Urgent | Multi-role service completeness hardening | после запуска трёх role-based shells следующий риск теперь в связности и зрелости cross-role flows |
| Important | Surface hardening and richer governance/teacher/student shells | richer provenance/confidence и deeper operational shells нужно строить уже поверх production contours |
| Important | Bootstrap/migration discipline as merge ritual | migration smoke должен выполняться системно, а не выборочно |
| Important | Extend governance/API regression matrix | после закрытия базового matrix нужна поддержка новых сценариев без drift |
| Important | Hardening of bootstrap/Alembic workflow | нужно закрепить repeatable startup и migration discipline |
| Important | UI/UX workspace contracts and payload alignment | нужен отдельный delivery track, чтобы не допустить backend-first drift |
| Important | Evaluation gates harness | Hebrew-first качество требует измеримости |
| Later | Real NLP/document pipeline | только после стабильного publish/review spine |
| Later | Speech/provider router runtime | Iteration 5 |

## Migration Path (current → target)
1. **Make it runnable:** добавить config/DI/app factory + FastAPI routes (Iteration 1).
2. **Make it trustworthy:** API truth tests, review gates/version snapshots/audit + workspace contracts и UX state rules (Iteration 1–2).
3. **Make it repeatable:** learning events + SRS queue + next actions (Iteration 2).
4. **Make it operable:** course/cohort/admin ops + library flows + performance + operational surfaces (Iteration 3).
5. **Make it Hebrew-premium:** NLP adapters + doc pipeline MVP + evaluation harness + Hebrew-premium surfaces (Iteration 4).
6. **Make it scalable:** provider router + CI/Docker + speech where needed (Iteration 5).
