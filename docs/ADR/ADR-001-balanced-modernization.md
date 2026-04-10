# ADR-001: Balanced Modernization

## Status
Accepted

## Context
Hebrew-first платформа работает с реальными документами, смешанными RTL/LTR, никуд, морфологической неоднозначностью и требованиями к explainability/контролю. Cloud-only подход ухудшает privacy/control и стоимость, а all-local подход может проигрывать в качестве на редких/сложных задачах и усложняет обновление.

## Decision
Выбираем Balanced Modernization:
- local Hebrew-first anchor для launch-critical контуров (морфология/никуд/ambiguity, базовые объяснения, базовые quality gates),
- cloud escalation path для сложных кейсов, строго через provider router с квотами/логированием.

## Consequences
- Cost: требуется контроль стоимости (router + quotas), но базовые сценарии не зависят от облака.
- Complexity: появится слой routing/observability, но он централизует риски.
- Flexibility: можно заменять провайдеров и локальные модели, не ломая домен/сервисы.

