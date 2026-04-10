# ADR-004: Mandatory Review Gates Before Publish

## Status
Accepted

## Context
AI-assisted контент (перевод, никуд, морфология, OCR) может содержать ошибки, которые в Hebrew-first контексте критичны (омография, морфологическая плотность, чтение без огласовок). Premium продукт требует доверия, объяснимости и audit trail.

## Decision
Publish возможен только после human-in-the-loop review:
- review bundles + decisions,
- версия артефакта фиксируется (snapshot) при publish,
- audit trail обязателен для действий publish/review.

## Consequences
- Workflow complexity: требуется reviewer queue и инструменты сравнения версий.
- Trust: повышается предсказуемость качества и прозрачность.
- Quality: можно строить гейты на confidence/ambiguity и не “прятать” низкую уверенность.

