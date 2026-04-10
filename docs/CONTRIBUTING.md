# Contributing

## Commit Message Convention
Conventional commits:
```text
type(scope): short description (max 72 chars)
```
Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`, `security`.

## Branch Strategy
- `main` (stable)
- `develop` (integration)
- `feat/*`, `fix/*`, `hotfix/*`, `chore/*`

## Code Style
- Python: Ruff (lint+format), type hints обязательны на публичных API
- No stubs/placeholders: никаких `TODO`, `pass`, `...`, `NotImplementedError` в production code paths

Target commands:
```bash
ruff check .
ruff format .
```

## Testing
- `pytest` (unit/integration/regression)
- Тесты детерминированные: без сети, без `time.sleep()`, без `datetime.now()` в assertions

Target commands:
```bash
pytest -q
pytest -q tests/unit
pytest -q tests/integration
pytest -q tests/regression
```

## PR Process
Checklist:
- [ ] Tests added/updated and passing
- [ ] No new security issues (no secrets committed, no SQL injection)
- [ ] Hebrew-first quality gates unaffected (see below)
- [ ] Docs updated if behavior changes
- [ ] Commit message follows convention

## Hebrew-First Quality Gates
These are release gates, not “nice to have”.
- Morphology accuracy gate
- Nikud/diacritics gate
- OCR/reading-order gate
- Glossary consistency gate
- Bilingual alignment gate
- Retrieval faithfulness gate
- Review workflow integrity gate (publish requires approval + version snapshot)

## Architecture Decisions (ADR)
ADR files live in [ADR/](ADR/). Add new ADR when:
- changing service boundaries,
- changing storage contract/schema patterns,
- changing routing/quality gate policies.

## Adding New Features
1. Confirm entry points and invariants in code (no guessing).
2. Prefer minimal diffs and patch slicing (foundation → core → tests/docs).
3. Add tests that would have caught the bug/feature regression.

