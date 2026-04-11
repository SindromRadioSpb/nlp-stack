# Gap Analysis — Current vs Target

Источник полного технического отчёта: [gap_analysis.md](../gap_analysis.md).

## Status Update (2026-04-11)
- PROMPT 6 завершён: ORM relationships реализованы в `infra/db/models/*`.
- PROMPT 7 завершён: async repositories + concrete `SQLAlchemyUnitOfWork` реализованы.
- Добавлены поведенческие async integration tests на SQLite (`aiosqlite`): `tests/integration/test_uow_repositories_async.py`.
- Верификация: `python -m pytest -q tests/integration/test_uow_repositories_async.py` → `4 passed`.

## Summary (layer-by-layer)
Текущее baseline (starter pack v0.2.0) даёт сильный “data spine” (SQL schema + DTO + часть сервисов + ORM/repositories/UoW), но отсутствуют ключевые производственные слои:
- Application Layer (config/DI/use-cases) — отсутствует.
- API Layer (FastAPI routes/auth/middleware) — отсутствует.
- NLP/AI adapters и document pipeline runtime — отсутствуют.

Это блокирует реализацию P0 сценариев, потому что нет системной точки входа и нет контролируемых boundary-интерфейсов на уровне API.

## Layer Readiness (from report)
| Layer | Readiness | Notes |
|---|---:|---|
| SQL migrations | 93–96% | raw SQL полные, но нет Alembic |
| Domain entities/policies | 68–84% | есть модель и тесты политик |
| DTO/contracts | 72–88% | покрывают core контуры, но runtime adapters отсутствуют |
| Services | 58–66% | core content/glossary/review/assignment/search частично, learning/analytics/course stubs |
| ORM/repositories/UoW | 84–92% | relationships + async repositories + concrete UoW + integration tests |
| Application/API | 0–5% | полностью отсутствуют |
| NLP/AI/document pipeline | 0–5% | полностью отсутствуют |

## Priority Matrix
| Priority | Work item | Why now |
|---|---|---|
| Urgent | Alembic bootstrap | migrations сейчас raw-only, риск дрейфа схемы |
| Urgent | Application Layer (`app/config.py`, `app/container.py`, `app/main.py`) | без этого нет runnable продукта |
| Urgent | API Layer (`api/v1/*`, auth/dependencies) | нет boundary-входов, невозможно интеграционное smoke API |
| Important | Replace service stubs (course/learning/analytics) | roadmap Iteration 2–3 зависит |
| Important | ORM query/index tuning | базовая корректность подтверждена, следующий шаг — производительность |
| Important | Evaluation gates harness | Hebrew-first качество требует измеримости |
| Later | Real NLP/document pipeline | только после стабильного publish/review spine |
| Later | Speech/provider router runtime | Iteration 5 |

## Migration Path (current → target)
1. **Make it runnable:** добавить config/DI/app factory + FastAPI routes (Iteration 1).
2. **Make it trustworthy:** review gates/version snapshots/audit + тесты на publish (Iteration 1–2).
3. **Make it repeatable:** learning events + SRS queue + next actions (Iteration 2).
4. **Make it operable:** course/cohort/admin ops + library flows + performance (Iteration 3).
5. **Make it Hebrew-premium:** NLP adapters + doc pipeline MVP + evaluation harness (Iteration 4).
6. **Make it scalable:** provider router + CI/Docker + speech where needed (Iteration 5).
