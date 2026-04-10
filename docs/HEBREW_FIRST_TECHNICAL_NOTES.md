# Hebrew-First Technical Notes

## RTL/LTR Rendering
- Всегда используйте split-view: Hebrew pane (RTL) отдельно от RU/EN pane (LTR) и отдельных панелей (morphology/glossary/notes).
- Для mixed-direction текстов (числа, латиница, формулы, код) тестируйте bidi в реальных PDF/OCR результатах. Ошибки reading order считаются дефектом P0.
- В payload храните отдельные поля: `source_text_he`, `adapted_text_he`, `aligned_text_ru` (а не “одна строка на всё”).

## Unicode Hebrew
- Работайте в UTF-8 end-to-end.
- Нормализация: избегайте “агрессивной” нормализации, которая удаляет combining marks (никуд). Если используете normalization, документируйте режим и пишите regression tests.

## Nikud/Diacritics
- Никуд живёт в Unicode combining marks (диапазон Hebrew combining marks). Любая обработка “strip accents” должна быть явным, опциональным шагом.
- Отображение: проверяйте шрифты и размер. На некоторых шрифтах и комбинациях зума никуд “плывёт”.

## Morphological Density
- Токенизация должна быть aware к префиксам/суффиксам (ו־, ה־, ב־, כ־, ל־, מ־ и т.д.) и к clitics.
- UI: показывайте анализ как артефакт: lemma, binyan, POS, features, confidence, ambiguity rank.

## Homograph Handling
- Омография в иврите не edge case. Всегда нужен ambiguity surface: показывать “не уверено” и позволять review/override.
- Гейты: low-confidence анализ не должен silently auto-approve downstream шаги (glossary generation, publish).

## Document Encoding (PDF/OCR)
- Hebrew PDF часто содержит сложный reading order (колонки, таблицы, mixed-direction). OCR/layout ошибки должны ловиться gate’ом.
- Храните provenance: ссылка на source segment/page + confidence.

## Font Stack
Рекомендации (пример для web):
- Hebrew: `Rubik`, `Assistant`, `Heebo`, `Arial Hebrew`, `Noto Sans Hebrew`
- RU/EN: `Inter`, `Roboto`, `Noto Sans`

## Input Methods
- Учтите переключение раскладки клавиатуры и ввод никуд (в редких сценариях). Для большинства учебных потоков никуд генерируется/показывается, а не вводится вручную.

