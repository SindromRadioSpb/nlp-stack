# ADR-002: Hebrew NLP Core as a Separate Layer

## Status
Accepted

## Context
Hebrew-first качество зависит от морфологии, лемматизации, никуд, обработки омографии и confidence/ambiguity сигналов. Если “спрятать” это внутрь LLM, система теряет тестируемость, заменяемость и возможность evaluation gates.

## Decision
Hebrew NLP Core выделяется как отдельный service boundary и отдельный adapter layer:
- контрактное API (DTO + Protocols),
- измеримые outputs (artifacts + confidence),
- отдельный eval/regression harness.

## Consequences
- Testability: можно строить golden sets и регрессировать независимо от LLM.
- Replacement: можно менять провайдера (YAP/HebPipe/Nakdan/LLM) без смены домена.
- Evaluation: качество становится управляемым, а не субъективным.

