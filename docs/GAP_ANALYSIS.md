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
- Дополнительно создан implementation-facing handoff layer: `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`, который собирает modules, screens, priorities, dependencies и integration hooks без ложных runtime claims.
- Дополнительно материализован code-level prep layer для future runtime families: `docs/NLP_PIPELINE_SPEECH_STACK_PREP.md`, `app/contracts/`, `app/adapters/`, optional dependency groups и prep smoke path.
- Surface-state hardening переведён в runtime: student/teacher/reviewer shells теперь возвращают explicit availability, empty/error/review-block semantics вместо implicit-only null semantics.
- Lifecycle summary углублён до richer operational side panels: publish readiness, assignment reach, learner uptake, freshness и stale dependency hints теперь runtime-backed.
- Первый operational provenance/confidence slice добавлен в текущие shells: review/version/audit/publish/source-derived trust markers уже видимы без смешения с future Hebrew NLP confidence.
- Добавлены dedicated regression suites для non-happy paths, operational panels, provenance/confidence и governance drift.
- Добавлен repeatable quality gate (`scripts/quality_gate.ps1`) и deterministic manual QA seed path (`scripts/seed_workspace_manual_qa.ps1`).
- Parallel modernization track теперь зафиксирован отдельно как non-mainline lab horizon: `docs/AI_NLP_MODERNIZATION_TRACK.md`.
- Реализован institutional breadth baseline: `course/cohort/admin` APIs и server-rendered operational surfaces больше не остаются planned-only.
- Реализован deterministic lexical retrieval baseline с shared search surface, deep-link rules и persisted retrieval traces.
- Реализован explicit evaluation preparation slice: evaluation run ledger, goldens/manifests, metrics harness и evaluation smoke.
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
- UI/UX execution/control plane — теперь ведётся как отдельный delivery track; Student Reading Workspace, Teacher Authoring Workspace, Reviewer/Governance Workspace, Course/Admin surfaces и shared search surface уже реализованы как production/operational slices.
- NLP/AI adapters и document pipeline runtime — по-прежнему отсутствуют; evaluation layer пока измеряет только current mainline shell/search/governance baseline.

Это больше не блокирует системный запуск приложения, но всё ещё ограничивает продуктовую полноту Iteration 1, глубину Hebrew-first сценариев и зрелость workspace delivery.

Planning note:
- **Strategic level:** service completeness остаётся незавершённым направлением до закрытия полного EP-002/EP-005 scope.
- **Immediate execution level:** текущий horizon уже включает surface hardening, operational trust slice, quality gate и manual QA fixtures; следующий фокус смещён на deeper service continuity и richer premium depth без premature NLP activation.
- **Immediate execution level (current window):** institutional breadth, deterministic retrieval и evaluation-prep baseline уже подняты; следующий tactical focus может смещаться к deeper breadth/maturity без premature Hebrew runtime activation.

## Layer Readiness (from report)
| Layer | Readiness | Notes |
|---|---:|---|
| SQL migrations | 90–95% | Alembic baseline есть, но нужна дальнейшая дисциплина миграций и bootstrap-проверок |
| Domain entities/policies | 68–84% | есть модель и тесты политик |
| DTO/contracts | 72–88% | покрывают core контуры, но runtime adapters отсутствуют |
| Services | 90–94% | institutional breadth, deterministic retrieval boundary и evaluation ledger уже добавлены; deeper maturity still remains |
| ORM/repositories/UoW | 86–93% | relationships + async repositories + concrete UoW + integration tests + explicit retrieval/evaluation repositories |
| Application/API | 76–84% | runnable baseline, behavioural coverage beyond smoke, course/admin/search/evaluation APIs now present |
| UI/UX execution/control plane | 88–93% | governing logic сильная, production shells включают institutional and shared-search slices; blueprint handoff layer зафиксирован; дальше нужны richer premium depth и disciplined implementation |
| NLP/AI/document pipeline | 0–5% | полностью отсутствуют |

## Priority Matrix
| Priority | Work item | Why now |
|---|---|---|
| Urgent | Institutional/search/eval baseline stabilization | только что реализованный breadth/search/eval prep должен быть удержан без drift |
| Important | Deeper course/cohort/admin maturity | breadth есть, дальше нужна operational depth |
| Important | Retrieval quality and evidence depth | lexical baseline есть, дальше нужен deeper retrieval maturity |
| Important | Evaluation/evidence harness expansion | prep slice реализован, но это ещё не full EP-009 |
| Important | Bootstrap/migration discipline as merge ritual | migration smoke должен выполняться системно, а не выборочно |
| Important | Extend governance/API regression matrix | базовый matrix уже расширен, но drift scenarios будут расти вместе с system breadth |
| Important | Manual QA and evidence discipline | deterministic seed artifacts теперь обязательны для trust-sensitive shell acceptance |
| Important | CI-backed merge discipline | local quality gate и GitHub Actions gate уже есть, следующий шаг — удерживать их как mandatory baseline |
| Important | UI/UX workspace contracts and payload alignment | delivery track уже запущен и требует ongoing sync with runtime |
| Important | Evaluation gates harness | Hebrew-first качество требует измеримости |
| Later | Real NLP/document pipeline | только после стабильного publish/review spine |
| Later | Speech/provider router runtime | Iteration 5 |

## Parallel Modernization Note
Strategic modernization recommendations больше не висят “между строк” и вынесены в отдельный non-mainline track:
- [AI_NLP_MODERNIZATION_TRACK.md](AI_NLP_MODERNIZATION_TRACK.md)

Это intentionally parallel horizon:
- useful for lab/prep;
- not active mainline runtime scope;
- dependent on current trustworthy-shell completion.

## Migration Path (current → target)
1. **Make it runnable:** добавить config/DI/app factory + FastAPI routes (Iteration 1).
2. **Make it trustworthy:** API truth tests, review gates/version snapshots/audit + workspace contracts и UX state rules (Iteration 1–2).
3. **Make it repeatable:** learning events + SRS queue + next actions (Iteration 2).
4. **Make it operable:** course/cohort/admin ops + library flows + shared search + evaluation prep (Iteration 3).
5. **Make it Hebrew-premium:** NLP adapters + doc pipeline MVP + full evaluation harness + Hebrew-premium surfaces (Iteration 4).
6. **Make it scalable:** provider router + CI/Docker + speech where needed (Iteration 5).
