# ADR-003: ContentPackage as Primary Aggregate

## Status
Accepted

## Context
В Hebrew-first EdTech ядро продукта строится вокруг lifecycle контента: импорт → разбор → обогащение → адаптация → review → publish → reuse. Document-centric подход усложняет работу с версиями, заданиями, и повторным использованием педагогических артефактов.

## Decision
Primary aggregate = `ContentPackage`.
- `SourceDocument` и `DocumentSegment` выступают входными артефактами.
- `TextUnit`, glossary artifacts, exercises и версии привязываются к `ContentPackage`.

## Consequences
- Versioning: snapshot/rollback проще делать по package.
- Review: review bundles/decisions естественно привязаны к package artifacts.
- Reuse: package может быть шаблоном/активом библиотеки.

