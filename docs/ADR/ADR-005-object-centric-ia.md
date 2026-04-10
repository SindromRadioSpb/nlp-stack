# ADR-005: Object-Centric IA

## Status
Accepted

## Context
Система оперирует объектами: content packages, text units, tokens/lemmas, glossary entries, exercises, review bundles, assignments. Menu-centric навигация размывает контекст и усложняет deep linking и multi-panel workflows.

## Decision
IA строится object-centric:
- “content → linguistic → pedagogical → assignment → review → analytics”,
- workspaces по ролям (Student/Teacher/Reviewer/Admin),
- контекст-панель и поиск как shared surfaces.

## Consequences
- UX patterns: multi-panel split views и контекстные панели становятся базовыми примитивами.
- Routing: deep links на объекты (package, token, review bundle) упрощают workflow.
- Complexity: требуется строгая модель объектов и стабильные идентификаторы.

