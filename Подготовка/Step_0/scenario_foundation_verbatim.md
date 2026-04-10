Отвечу как senior product strategist для AI/EdTech и UX architect production-grade языковых платформ с фокусом на Hebrew-first продукты.

## 1. Executive Summary

После просмотра ваших внутренних материалов стало ясно, что вы уже мыслите продукт не как чат-оболочку, а как Hebrew-first систему на Python с desktop/UI, NLP/document processing, he+ru+en, local/hybrid deployability и модульной модернизацией стека. Внутренний migration-документ дополнительно фиксирует, что ключевые технические рычаги качества для Hebrew-first — это retrieval+rеранкер, document pipeline, классическая Hebrew-морфология и строгая evaluation/observability логика. fileciteturn2file4 fileciteturn3file0

Главный продуктовый вывод: для направления «русский ↔ иврит» премиальный продукт должен проектироваться не вокруг одного “AI tutor”, а вокруг **двух взаимосвязанных контуров**:  
**(1)** student learning loop: читать → понимать → разбирать форму/лемму/никуд → тренироваться → повторять → сдавать;  
**(2)** teacher/content ops loop: импортировать материал → разобрать документ → адаптировать под уровень → создать упражнения/глоссарий → проверить → опубликовать → переиспользовать. Именно второй контур чаще всего недооценивают, хотя он определяет реальную пригодность продукта для преподавателей и методистов. Это согласуется и с актуальной EdTech-литературой: GenAI в образовании уходит от “просто генерации” к ресурсной разработке, персонализированной поддержке, средам практики и workflow-интеграции. ([sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S0742051X25003130))

Главный Hebrew-first вывод: сценарный фундамент обязан исходить из того, что иврит — это не просто еще один язык интерфейса. Для учебного и продуктового дизайна критичны абджадная письменность, никуд, омография, морфологическая плотность, префиксально-суффиксальная упаковка, RTL/LTR-смешение, реальные документы без огласовок и необходимость объяснений на русском. Академические источники прямо показывают, что для изучающих Hebrew/Arabic отсутствие гласных в письме создает фонетическую неоднозначность, широкую омографию и морфологическую непредсказуемость, а значит нужны специальные pedagogical interventions и усиление metalinguistic awareness. ([mdpi.com](https://www.mdpi.com/2227-7102/14/7/765))

Поэтому проектировать надо не “набор функций”, а **workspace-систему** из нескольких режимов: Student Mode, Teacher Authoring Mode, Review/QA Mode, Content Library Mode, Course/Admin Mode. Основа IA/UI должна строиться вокруг content packages, bilingual split views, glossary-aware workflows, review gates, audit trail и role-based depth. Это поддерживается и современными практиками адаптивного обучения, где AI-системы подстраивают сложность, дают targeted feedback, а роль преподавателя смещается в сторону интерпретации AI-инсайтов, контроля и дифференцированной педагогики. ([link.springer.com](https://link.springer.com/article/10.1007/s44217-025-00908-6))

Если резюмировать в одном абзаце:  
**P0-фундамент** для старта проектирования — это не STT/TTS и не “агенты”, а  
1) content model,  
2) role model,  
3) document-to-learning pipeline,  
4) bilingual/Hebrew linguistic analysis surface,  
5) teacher authoring + review workflow,  
6) student adaptive practice loop,  
7) trust/QA/governance layer.  
Без этого выбирать UI, IA и NLP-стек преждевременно.

---

## 2. Assumptions and Scope

Ниже — рамка, в которой выполнена проработка.

| Параметр | Рабочее допущение |
|---|---|
| Тип продукта | premium production-grade application, не демо |
| Основной вектор | изучение иврита русскоязычными студентами + профессиональная подготовка материалов ивритоязычными преподавателями |
| Языковая логика | Hebrew-first; русский — язык объяснения, поддержки, адаптации, метаязыка; английский — служебный и интеграционный |
| Базовая платформа | desktop-first / professional workspace-first, с возможным web/mobile companion |
| Контент | слова, леммы, формы, фразы, тексты, задания, PDF, таблицы, изображения, аудио, bilingual docs, glossaries, teacher notes |
| Пользователи | студенты, преподаватели, методисты, редакторы, кураторы, администраторы, контент-операторы |
| Требования к качеству | controllability, explainability, human approval points, auditability |
| Архитектурный контекст | модульная NLP/AI система с local/hybrid ориентацией и документным пайплайном |
| Дидактическая рамка | action-oriented progression по типу CEFR, но адаптированная под Hebrew-first задачи |

Это допущение согласуется с вашими внутренними материалами: продукт описан как Hebrew-first, Python-based, document-heavy, multilingual he+ru+en system с local/hybrid deployability и modular replacement logic. fileciteturn2file4 fileciteturn3file0

Для уровневой логики я беру CEFR не как жесткую кальку, а как нейтральный каркас: он language-neutral, action-oriented и делит языковую деятельность на reception, production, interaction и mediation, а также дает “can do” уровни A1–C2. Для Hebrew это полезно именно как scaffolding для progression design, но не как достаточное описание самих Hebrew-специфических трудностей. ([languages.huji.ac.il](https://languages.huji.ac.il/cefr))

---

## 3. Preconditions Check

| Проверка | Статус | Комментарий |
|---|---|---|
| Изучена проектная документация | Да | просмотрены внутренние Hebrew-first/migration материалы fileciteturn2file4 fileciteturn3file0 |
| Изучены современные внешние практики | Да | академические и отраслевые источники EN/HE/RU про EdTech, GenAI, Hebrew learning, RTL UX, assessment |
| Целевые роли понятны | Частично | ядро ролей ясно; возраст/институциональный контур не зафиксирован |
| Продуктовые цели понятны | Да | обучение + authoring + adaptation + QA |
| Ограничения понятны | Да | Hebrew-first, premium UX, trust, role stratification, real workflows |
| Зависимости выявлены | Да | document pipeline, linguistic layer, review workflow, retrieval, role model |
| Критические blind spots отсутствуют | Нет | есть несколько критичных неопределенностей |
| Данных достаточно для discovery-grade проработки | Да | достаточно для сценарного фундамента, недостаточно для финальной roadmap-заморозки |

Вывод: для **предпроектной** проработки данных достаточно; для **implementation planning** без дополнительных решений останутся риски scope drift.

---

## 4. Missing Information / Unknowns / Temporary Assumptions

### Что неясно
1. Основной возрастной сегмент: взрослые, школьники, студенты вузов, репатрианты, mixed.  
2. Формат рынка: B2C, B2B для ульпанов/школ/вузов, или hybrid.  
3. Кто primary buyer: сам студент, преподаватель, школа, издатель, образовательная сеть.  
4. Что считается “успехом”: самостоятельное чтение, разговор, экзамен, академический иврит, профессиональный иврит, интеграция в Израиле.  
5. Нужна ли реальная LMS/gradebook интеграция или достаточно assignment workflow.  
6. Насколько обязательны collaboration и multi-user editorial pipelines.  
7. Насколько строг offline/on-prem режим.  
8. Какие типы документов будут доминировать: учебные тексты, технические PDF, школьные worksheets, сканы, презентации, аудио.  
9. Нужна ли официальная certification/exam alignment.  
10. Какой уровень human review обязателен по умолчанию.

### Почему это критично
Эти решения напрямую меняют:
- IA продукта,
- роль teacher/admin surface,
- глубину review workflow,
- приоритет STT/TTS,
- требования к analytics,
- схему прав доступа,
- business model,
- объем инфраструктуры.

### Как это влияет на сценарии
- При B2C в приоритете onboarding, daily loop, habit formation, low-friction UX.  
- При B2B/academic в приоритете course authoring, assessment integrity, review queues, admin, analytics.  
- При technical Hebrew резко растет приоритет glossary/terminology/document workflows.  
- При repatriation/ulpan растет приоритет survival communication, speech, leveled reading, teacher-managed cohorts.

### Временные допущения
Я временно принимаю следующее:
- ядро — взрослые и late-teen learners;
- продукт hybrid: B2C + teacher-led institutional use;
- основной формат — desktop-first professional workspace;
- human approval обязателен для teacher-published materials;
- course/assignment model нужен с первого этапа;
- technical/professional Hebrew — не edge-case, а отдельная целевая ветка.

---

## 5. User Roles and Role Profiles

### 5.1 Ролевые профили

| Роль | JTBD | Основные цели | Вторичные цели | Типовые боли | Критические барьеры | Контекст | Частота | Цена ошибки | UI требования | AI/NLP требования | Что такое premium |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. Русскоязычный студент с нуля | “Понять базовый иврит без постоянной перегрузки” | алфавит/чтение/базовые шаблоны | уверенность, микроуспехи | непонятное письмо, RTL, никуд, темп | когнитивная перегрузка | дома, короткие сессии | ежедневно | высокая: бросает обучение | ultra-low friction, wizard, one-task screens | точные базовые объяснения, TTS, morphology-lite | ощущение, что продукт “ведет за руку” |
| 2. Beginner/intermediate | “Перейти от отдельных слов к реальному тексту” | чтение, формы, базовая грамматика, письмо | домашки, экзамен | вижу форму, не узнаю лемму | омографы, приставки, отсутствие гласных | курс/самообучение | ежедневно/через день | высокая | split view, inline hints, progress memory | lemma/form parsing, guided feedback | быстрый разбор без хаоса |
| 3. Продвинутый студент | “Работать с аутентичным контентом” | сложные тексты, speaking/writing, nuance | экзамены, академический иврит | слишком примитивные объяснения | низкая глубина анализа | академический/профессиональный контекст | часто | средне-высокая | expert mode, dense workspace | advanced semantics, register, discourse feedback | глубина без потери контроля |
| 4. Technical/professional student | “Освоить доменный иврит по профессии” | термины, docs, phrase banks | переводы, workplace readiness | общие курсы не покрывают domain terms | нет termbase/glossary | учеба/работа | часто | очень высокая | document + glossary + notes | terminology extraction, domain translation | профессиональная точность |
| 5. Ивритоязычный преподаватель | “Быстро делать качественные материалы” | уроки, задания, объяснения | reuse, differentiation | ручная подготовка долго стоит | русскоязычная адаптация | подготовка к уроку | еженедельно | очень высокая | authoring studio, templates, batch | controlled generation, adaptation, QA | экономия времени без потери качества |
| 6. Ивритоязычный преподаватель для русскоязычных | “Сделать Hebrew понятным русскоязычным” | адаптация, комментарии на русском | bilingual release | трудно объяснять по-русски точно | языковой барьер объяснения | mixed teacher workflow | очень часто | очень высокая | side-by-side bilingual authoring | glossary-aware ru explanations | ощущение “двуязычного ассистента редактора” |
| 7. Методист / автор | “Собрать согласованный курс” | structure, levels, progression | шаблоны, reuse | разрозненный контент | нет common framework | курс/программа | регулярно | очень высокая | curriculum map, content graph | leveling, metadata, reuse logic | управление системой, а не файлами |
| 8. Редактор / reviewer / QC | “Не пустить в публикацию слабый контент” | factuality, language accuracy | consistency | AI-шум, дрейф терминов | нет audit/version diff | review queue | регулярно | очень высокая | review inbox, diff, approval gates | confidence, source trace, compare versions | контроль и прозрачность |
| 9. Куратор / администратор | “Управлять курсами, ролями, библиотеками” | access, publishing, usage | analytics, governance | хаос ролей и ресурсов | нет project/global model | институциональный | ежедневно/еженедельно | очень высокая | admin console, role-aware IA | usage analytics, configuration | предсказуемость и управляемость |
| 10. Лингвист / переводчик / NLP-оператор | “Поддерживать языковое качество системы” | glossary, termbase, QA datasets | linguistic policy | hidden model drift | слабый tooling | backstage ops | регулярно | очень высокая | pro tools, bulk ops | morphology, diacritics, terminology | precision toolkit |

### 5.2 Вывод по ролям

Продукт **не может** быть спроектирован как единая поверхность для всех. Уже на уровне ролей видно минимум четыре distinct UX strata:
- student low-friction,
- student expert,
- teacher authoring,
- reviewer/admin operations.

---

## 6. Scenario Taxonomy

| Категория | Что входит | Для чего нужна в продукте |
|---|---|---|
| A. Учебные сценарии студента | чтение, словарь, формы, грамматика, SRS, задания, speaking/writing | ядро learning value |
| B. Сценарии преподавателя | authoring, adaptation, exercise generation, checking | ядро institutional value |
| C. Методические сценарии | course design, alignment, reuse, template systems | масштабируемость и согласованность |
| D. AI/NLP-assisted workflows | parsing, morphology, translation, simplification, TTS/STT, retrieval | дифференциация и automation |
| E. Сценарии контента и документов | import, OCR, extraction, package creation, export | работа с реальными материалами |
| F. Качество, доверие, контроль | review, approval, confidence, rollback, audit | product trust |
| G. UX/workspace | onboarding, modes, deep linking, bulk ops, context memory, RTL UX | usability + premium feel |
| H. Административные/платформенные | libraries, permissions, analytics, configuration, privacy | эксплуатационная зрелость |

Современные источники показывают, что в language learning и teacher development GenAI наиболее устойчиво закрепляется не в одной узкой функции, а в сочетании resource development, feedback, implementation/integration, personalized support и learning environments. Это полностью подтверждает необходимость именно такой многослойной taxonomy. ([sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S2666920X25000852))

---

## 7. Prioritized Scenario Catalog

Ниже — широкая карта сценариев. Детальная расшифровка критических сценариев идет дальше.

| ID | Сценарий | Категория | Роль | Приоритет | Ценность продукту | Ценность пользователю | Ключевая зависимость |
|---|---|---|---|---|---|---|---|
| S01 | First-use onboarding by goal | G | студент с нуля | P0 | activation | снижает drop-off | role model |
| S02 | Leveled bilingual reading workspace | A | все студенты | P0 | core retention | понимание текста | content model |
| S03 | Token → lemma → morphology drilldown | A/D | beginner+ | P0 | differentiator | снимает “не узнаю форму” | morphology layer |
| S04 | Nikud-aware pronunciation card | A/D | beginner+ | P1 | Hebrew-fit | чтение/произношение | diacritics + TTS |
| S05 | Context glossary lookup | A/D | все студенты | P0 | reuse + retention | словарь без выхода из контекста | glossary store |
| S06 | Adaptive practice after reading | A | все студенты | P0 | habit loop | закрепление | analytics + item model |
| S07 | SRS/repetition loop | A | все студенты | P1 | retention | долговременная память | review engine |
| S08 | Writing with guided feedback | A/D | intermediate+ | P1 | depth | улучшение письма | feedback engine |
| S09 | Speaking practice with STT/TTS | A/D | student | P2 | premium effect | разговорная тренировка | speech stack |
| S10 | Exam preparation mode | A | student | P1 | monetizable | измеримый outcome | assessment model |
| S11 | Technical Hebrew document study | A/E | technical student | P1 | niche moat | проф. лексика | document pipeline |
| S12 | Teacher imports source document | B/E | teacher | P0 | content pipeline | быстрый старт материала | parser/OCR |
| S13 | Teacher adapts text to level | B/D | teacher | P0 | high leverage | time saved | leveling rules |
| S14 | Teacher generates ru explanations | B/D | teacher | P0 | bilingual differentiation | снимает русскоязычный барьер | translation + glossary |
| S15 | Teacher creates glossary/term set | B/E | teacher | P0 | reuse + quality | точность терминов | termbase |
| S16 | Teacher creates exercise pack | B/D | teacher | P0 | course ops | готовый урок | item templates |
| S17 | Teacher assembles lesson path | B/C | teacher/methodist | P1 | coherence | курс не рассыпается | curriculum model |
| S18 | Teacher checks student answers | B/D | teacher | P1 | workflow value | экономия времени | grading/feedback |
| S19 | Reviewer approves generated content | F | reviewer | P0 | trust | публикация без стыда | approval workflow |
| S20 | Version compare + rollback | F | reviewer/editor | P1 | safety | восстановление ошибок | versioning |
| S21 | Confidence/source trace panel | F/D | reviewer/teacher | P1 | explainability | обоснование решений | retrieval + logs |
| S22 | Course/module design by methodology | C | methodist | P1 | strategic | системность | curriculum graph |
| S23 | Template-driven course authoring | C | methodist | P1 | scalability | reuse | template system |
| S24 | Shared library of texts/tasks/glossaries | H | teacher/admin | P0 | institutional moat | reuse | content library |
| S25 | Global vs project glossary resources | H | teacher/admin/linguist | P0 | governance | согласованность | scope model |
| S26 | Review queue for pending materials | F/G | editor/reviewer | P0 | quality ops | понятный контроль | review inbox |
| S27 | Assignment publish to cohort | B/H | teacher/curator | P1 | operational | доставка материалов | cohort model |
| S28 | Progress analytics by learner/cohort | H | teacher/admin | P1 | management | visibility | analytics |
| S29 | Personal workspace memory | G | student/teacher | P1 | usability | continuity | state persistence |
| S30 | Multi-panel authoring workspace | G | teacher/editor | P0 | premium feel | speed + control | IA surface |
| S31 | Bulk glossary/tag/review ops | G/F | teacher/editor | P1 | pro productivity | time saving | bulk engine |
| S32 | Deep links between text/glossary/task/review | G | all pro roles | P0 | flow quality | no context loss | routing |
| S33 | Role/permission management | H | admin | P0 | enterprise readiness | safe collaboration | RBAC |
| S34 | AI/NLP config + fallback policies | H/D | admin/NLP operator | P2 | ops control | reliability | provider layer |
| S35 | Audit trail for content lifecycle | F/H | reviewer/admin | P1 | trust/compliance | accountability | event log |
| S36 | Offline/local mode for sensitive content | H | admin/institution | P2 | strategic deployability | privacy | local stack |
| S37 | OCR correction workflow | E/F | teacher/editor | P1 | document quality | исправление сканов | OCR QA |
| S38 | PDF/table/image to lesson package | E/D | teacher | P1 | strong moat | real-doc workflow | parser + extractors |
| S39 | Human-in-the-loop translation approval | D/F | teacher/reviewer | P0 | trust | usable bilingual materials | translation QA |
| S40 | Bilingual export/publication | E/H | teacher/admin | P2 | distribution | reuse outside app | publishing/export |

### Вывод по каталогу
Без S02/S03/S05/S06/S12/S13/S14/S15/S16/S19/S24/S30/S32/S33 начинать разработку как premium-продукта нельзя.

---

## 8. Student Scenarios

### 8.1 Student Journey Map

| Этап | Состояние пользователя | Нужный сценарий | Что должен почувствовать пользователь |
|---|---|---|---|
| Первый вход | тревога, неясность | onboarding by goal and level | “мне понятно, с чего начать” |
| Первый успех | минимальное понимание | bilingual reading + glossary + TTS | “я реально понял кусок иврита” |
| Формирование модели языка | формы путаются | lemma/morphology drilldown | “я вижу, как язык устроен” |
| Практика | нужно закрепление | adaptive tasks + SRS | “система помнит, что мне трудно” |
| Регулярное использование | нужен ритм | continuity, saved context, streaks without gamification noise | “продукт подстраивается под меня” |
| Уверенное владение | нужен рост сложности | expert mode, authentic docs, writing/speaking | “это уже профессиональный инструмент, а не тренажер для детей” |

CEFR-рамка полезна именно здесь: прием, продукция, взаимодействие и mediation должны быть представлены как разные поверхности и прогресс-треки, а не слиты в один “уровень языка”. ([coe.int](https://www.coe.int/en/web/portfolio/the-common-european-framework-of-reference-%20for-languages-learning-teaching-assessment-cefr-))

### 8.2 Критические student scenarios

#### SS-1. Leveled bilingual reading workspace
| Поле | Описание |
|---|---|
| Название | Leveled bilingual reading workspace |
| Категория | A / G |
| Роль | студент beginner/intermediate |
| Приоритет | P0 |
| Ценность для продукта | главное daily-return surface |
| Ценность для пользователя | быстрый переход от “ничего не понимаю” к пониманию текста |
| Цель пользователя | читать иврит без постоянного выхода во внешние словари |
| Задача пользователя | открыть текст, видеть перевод/подсказки по запросу, а не сплошняком |
| Триггер | получил материал или сам открыл текст |
| Предусловия | есть структурированный текст, сегментация, bilingual units |
| Happy path | выбрать текст → открыть split view → читать фрагментами → вызывать подсказки по слову/фразе → отметить трудные места |
| Альтернативные ветви | beginner mode с более плотными подсказками; expert mode почти без подсказок |
| Edge cases | mixed RTL/LTR, таблицы, цитаты, термины, номера |
| Failure modes | плохой layout, перевод шумит, подсказки заслоняют текст |
| Что в UI | split view: text / translation / notes; collapsible hints; “show less help” |
| Что в backend | alignment, phrase segmentation, glossary resolution, retrieval |
| Артефакты | reading state, unknown words, notes, mastery signals |
| Зависимости | content model, glossary, alignment, RTL rendering |
| Риски качества | ложное выравнивание, слишком агрессивные подсказки |
| Метрика успеха | completion rate, dwell time, hint dependency decay |
| Premium polish | мгновенность, аккуратная типографика RTL, no clutter |
| Hebrew-first важность | для иврита split-view критичнее, чем для прозрачных орфографий |

#### SS-2. Token → lemma → morphology drilldown
| Поле | Описание |
|---|---|
| Название | Morphology drilldown |
| Категория | A / D |
| Роль | beginner/intermediate/technical |
| Приоритет | P0 |
| Ценность для продукта | главный Hebrew-specific differentiator |
| Ценность для пользователя | снимает боль “я знаю слово, но не узнаю форму” |
| Цель пользователя | понять форму, корень, биньян, время, род, число, приставки |
| Задача | кликнуть по слову и получить понятный разбор |
| Триггер | непонятная форма в тексте |
| Предусловия | токенизация, лемматизация, morphology layer |
| Happy path | click token → open card → see lemma/form/explanation/examples |
| Альтернативы | student-simple vs expert-linguistic card |
| Edge cases | омографы, clitics, niqqud ambiguity |
| Failure modes | неверная лемма, слишком академическая подача |
| UI | popover/card, tabs: simple / full analysis / examples |
| Backend | morphological segmentation, ambiguity ranking |
| Артефакты | saved difficult forms, personalized weak spots |
| Зависимости | morphology engine, glossary, example bank |
| Риски качества | overconfidence on ambiguous forms |
| Метрика | form recognition improvement; repeated lookup reduction |
| Premium polish | объяснение человеческим языком + link to similar patterns |
| Hebrew-first важность | это ядро Hebrew usability, без него продукт теряет смысл |

#### SS-3. Nikud-aware pronunciation card
| Поле | Описание |
|---|---|
| Название | Pronunciation and niqqud support |
| Категория | A / D |
| Роль | beginner/reading learner |
| Приоритет | P1 |
| Ценность продукту | сильный “Hebrew-native” эффект |
| Ценность пользователю | связывает письмо, звук, словоформу |
| Цель | услышать и понять произношение формы |
| Задача | открыть карточку → увидеть никуд/транслит/аудио |
| Триггер | сомнение в чтении |
| Предусловия | TTS/G2P/diacritics policy |
| Happy path | click → hear → compare with translit and stressed syllable |
| Альтернативы | teacher may hide translit later |
| Edge cases | proper names, foreign borrowings, domain terms |
| Failure modes | ложное ударение, неверный никуд |
| UI | compact audio card, repeat slow/normal |
| Backend | diacritization or curated pronunciation entries |
| Артефакты | pronunciation history |
| Зависимости | speech layer, lexicon |
| Риски качества | incorrect pronunciation damages trust |
| Метрика | user replay + oral accuracy improvement |
| Premium polish | clean audio UX, no lag, no noisy synthetic voice |
| Hebrew-first важность | для иврита произношение и никуд нельзя отложить “на потом” |

#### SS-4. Adaptive practice after reading
| Поле | Описание |
|---|---|
| Название | Post-reading adaptive practice |
| Категория | A |
| Роль | все студенты |
| Приоритет | P0 |
| Ценность продукту | удержание и measurable learning |
| Ценность пользователю | превращает чтение в усвоение |
| Цель | закрепить только что изученное |
| Задача | пройти мини-набор задач по слабым местам |
| Триггер | завершил фрагмент/урок |
| Предусловия | item model, analytics, mastery model |
| Happy path | system proposes 3–7 targeted tasks |
| Альтернативы | quick mode / exam mode / deep mode |
| Edge cases | усталость, перегрузка, слишком много unknowns |
| Failure modes | нерелевантные задания, monotony |
| UI | frictionless “next best step” |
| Backend | learner model, difficulty adaptation |
| Артефакты | mastery updates, queue for SRS |
| Зависимости | analytics, exercise engine |
| Риски качества | bad adaptation reduces trust |
| Метрика | task success + spaced recall retention |
| Premium polish | one-click continuation, elegant summaries |
| Hebrew-first важность | помогает стабилизировать морфологию и омографию через повторное извлечение |

#### SS-5. Technical Hebrew document study
| Поле | Описание |
|---|---|
| Название | Study from authentic technical document |
| Категория | A / E |
| Роль | technical student |
| Приоритет | P1 |
| Ценность продукту | vertical moat |
| Ценность пользователю | учится на реальных документах, а не искусственных текстах |
| Цель | понять документ и извлечь профессиональные термины/фразы |
| Задача | открыть PDF/doc → видеть terms, notes, translation, tasks |
| Триггер | получил технический материал |
| Предусловия | parser, term extraction, glossary |
| Happy path | doc imported → terms highlighted → exercises generated |
| Альтернативы | study mode / translation mode / term mode |
| Edge cases | tables, formulas, mixed Hebrew-English |
| Failure modes | OCR/layout corruption, wrong terms |
| UI | split doc + glossary + notes + tasks |
| Backend | parsing, OCR, terminology |
| Артефакты | term set, notes, study cards |
| Зависимости | document pipeline |
| Риски качества | domain mistranslation |
| Метрика | term recognition and doc comprehension |
| Premium polish | stable handling of ugly real-world docs |
| Hebrew-first важность | real Hebrew usage lives in messy documents |

---

## 9. Teacher Scenarios

### 9.1 Teacher Journey Map

| Этап | Цель | Обязательный сценарий |
|---|---|---|
| Source intake | взять исходный материал | import/parse |
| Adaptation | подогнать под уровень и русскоязычную аудиторию | level adaptation + ru explanations |
| Pedagogical packaging | сделать урок | glossary + exercises + lesson path |
| Review | проверить качество | review queue + approval |
| Publishing | выдать студенту/группе | assignment publish |
| Monitoring | понять, что сработало | analytics |
| Reuse | использовать снова | templates + libraries + versions |

Современные исследования по teacher development и GenAI показывают, что наибольшую ценность дают resource development, personalized support и controlled learning environments, а не “автономный учитель-ИИ”. Это прямо поддерживает teacher-centered authoring model с review gates. ([sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S0742051X25003130))

### 9.2 Критические teacher scenarios

#### TS-1. Teacher imports source document
| Поле | Описание |
|---|---|
| Название | Source document import |
| Категория | B / E |
| Роль | teacher |
| Приоритет | P0 |
| Ценность продукту | входная точка контентного контура |
| Ценность пользователю | не переписывать материал вручную |
| Цель | превратить документ в рабочий обучающий объект |
| Задача | загрузить PDF/scan/slides/table/image/audio |
| Триггер | подготовка урока |
| Предусловия | parser/OCR/ingestion |
| Happy path | upload → detect structure → preview units |
| Альтернативы | batch import, quick import, scan correction |
| Edge cases | плохой OCR, RTL tables, mixed languages |
| Failure modes | broken reading order |
| UI | import wizard + preview + correction step |
| Backend | OCR, layout, parsing |
| Артефакты | structured content package |
| Зависимости | document intelligence |
| Риски качества | garbage in → garbage everywhere |
| Метрика | successful parse rate; manual correction minutes |
| Premium polish | trustworthy preview and easy correction |
| Hebrew-first важность | Hebrew docs with RTL and niqqud/no-niqqud are fragile |

#### TS-2. Teacher adapts text to learner level
| Поле | Описание |
|---|---|
| Название | Level adaptation |
| Категория | B / D |
| Роль | teacher |
| Приоритет | P0 |
| Ценность продукту | high leverage feature |
| Ценность пользователю | экономия часов на адаптации |
| Цель | упростить, не убив смысл и педагогику |
| Задача | выбрать целевой уровень и adaptation policy |
| Триггер | исходный текст слишком сложен |
| Предусловия | content package, level descriptors |
| Happy path | choose target level → generate adaptation → review changes |
| Альтернативы | lexical-only, syntax-only, with/without Russian notes |
| Edge cases | legal/technical accuracy, culture-bound references |
| Failure modes | oversimplification, terminology drift |
| UI | side-by-side original/adapted/diff |
| Backend | simplification, lexical control, glossary constraints |
| Артефакты | adapted version + diff + rationale |
| Зависимости | level model, glossary |
| Риски качества | distorted content |
| Метрика | teacher edit distance; learner comprehension |
| Premium polish | deterministic diff, editable sentence-by-sentence |
| Hebrew-first важность | adaptation must preserve Hebrew morphology cues, not flatten everything |

#### TS-3. Teacher generates Russian explanations
| Поле | Описание |
|---|---|
| Название | Russian pedagogical explanation generation |
| Категория | B / D |
| Роль | Hebrew-speaking teacher for Russian-speaking learners |
| Приоритет | P0 |
| Ценность продукту | core bilingual differentiation |
| Ценность пользователю | removes authoring bottleneck |
| Цель | объяснить грамматику/лексику/контекст понятным русским |
| Задача | select text/form/rule → generate ru explanation |
| Триггер | нужен комментарий для группы |
| Предусловия | translation + pedagogy templates |
| Happy path | select fragment → choose explanation style → edit → save |
| Альтернативы | short note / full explanation / comparative explanation |
| Edge cases | false friends, culturally loaded examples |
| Failure modes | literal but pedagogically useless explanations |
| UI | inline note composer with tone/length controls |
| Backend | explanation generation with glossary and level context |
| Артефакты | teacher notes, reusable explanations |
| Зависимости | glossary, leveling |
| Риски качества | wrong pedagogical metalanguage |
| Метрика | teacher acceptance rate |
| Premium polish | concise, editable, reusable comments |
| Hebrew-first важность | именно ru explanatory layer makes product viable for this audience |

#### TS-4. Teacher builds glossary/term set
| Поле | Описание |
|---|---|
| Название | Glossary / term set creation |
| Категория | B / E |
| Роль | teacher / technical teacher |
| Приоритет | P0 |
| Ценность продукту | quality spine |
| Ценность пользователю | терминологическая устойчивость |
| Цель | закрепить правильные эквиваленты и пояснения |
| Задача | approve terms, meanings, examples, usage scope |
| Триггер | работа с новым текстом/темой |
| Предусловия | extraction, term suggestions |
| Happy path | extract candidates → review → approve → publish to lesson |
| Альтернативы | global glossary / course glossary / lesson glossary |
| Edge cases | polysemy, near-synonyms, domain conflicts |
| Failure modes | term drift across lessons |
| UI | glossary workbench, bulk approve/edit |
| Backend | term extraction, dedupe, scope logic |
| Артефакты | glossary, phrase bank, term memory |
| Зависимости | termbase, extraction |
| Риски качества | inconsistent translation choices |
| Метрика | glossary reuse rate; correction rate |
| Premium polish | bulk operations + provenance + scope clarity |
| Hebrew-first важность | Hebrew professional vocabulary needs curated control, not generic MT |

#### TS-5. Teacher creates exercise pack
| Поле | Описание |
|---|---|
| Название | Exercise pack authoring |
| Категория | B / D |
| Роль | teacher |
| Приоритет | P0 |
| Ценность продукту | turns content into pedagogy |
| Ценность пользователю | one document becomes a lesson |
| Цель | получить пакет упражнений разного типа |
| Задача | choose exercise types and target skill |
| Триггер | lesson preparation |
| Предусловия | structured content + glossary |
| Happy path | generate draft items → review/edit → assign |
| Альтернативы | reading, morphology, listening, writing, speaking packs |
| Edge cases | ambiguous answers, multiple valid forms |
| Failure modes | low-quality distractors |
| UI | template gallery + batch editor |
| Backend | item generation + answer schema |
| Артефакты | question bank, assignment pack |
| Зависимости | item model, level model |
| Риски качества | misleading exercises |
| Метрика | teacher edit burden; learner outcomes |
| Premium polish | editable in batch, no black-box traps |
| Hebrew-first важность | tasks must respect form/lemma/nikud realities |

#### TS-6. Teacher publishes assignment to cohort
| Поле | Описание |
|---|---|
| Название | Assignment publish |
| Категория | B / H |
| Роль | teacher / curator |
| Приоритет | P1 |
| Ценность продукту | closes loop |
| Ценность пользователю | usable classroom workflow |
| Цель | выдать материал группе с правильными deadlines/settings |
| Задача | select cohort → publish package |
| Триггер | material ready |
| Предусловия | course/cohort model |
| Happy path | assign → notify → monitor progress |
| Альтернативы | individual adaptation, cohort variants |
| Edge cases | mixed levels in one cohort |
| Failure modes | wrong version published |
| UI | publish dialog with review summary |
| Backend | assignment objects, permissions |
| Артефакты | assignment, due date, access policies |
| Зависимости | course/admin layer |
| Риски качества | accidental release of unapproved content |
| Метрика | publish errors, completion rates |
| Premium polish | explicit version and audience confirmation |
| Hebrew-first важность | mixed-level Hebrew groups need differentiated release controls |

---

## 10. Methodist / Editor / Reviewer Scenarios

### 10.1 Ключевые сценарии

#### MR-1. Curriculum and level alignment
- **Категория:** C  
- **Роль:** methodist  
- **Приоритет:** P1  
- **Суть:** собрать курс не как линейный список файлов, а как карту capabilities: vocabulary, morphology, reading, mediation, writing, speaking.  
- **UI:** curriculum map, dependency view, coverage heatmap.  
- **Backend:** metadata graph, level descriptors, content tagging.  
- **Особая Hebrew-first важность:** progression нельзя строить только по темам; нужны отдельные траектории для morphology awareness, nikud support и document literacy.  
- **Метрика:** coverage completeness, reuse rate, progression coherence.

#### MR-2. Review queue and approval gate
- **Категория:** F / G  
- **Роль:** reviewer/editor  
- **Приоритет:** P0  
- **Суть:** весь AI-сгенерированный и imported content должен попадать в explicit review state перед публикацией.  
- **UI:** inbox, severity flags, diff, approve/reject/request-changes.  
- **Backend:** workflow states, audit trail, version compare.  
- **Почему важно:** исследования по GenAI feedback/use в education подчеркивают проблемы неточности, missed critical points и потребность в human oversight. ([link.springer.com](https://link.springer.com/article/10.1007/s11528-025-01100-1))

#### MR-3. Version comparison and rollback
- **Категория:** F  
- **Роль:** editor/reviewer  
- **Приоритет:** P1  
- **Суть:** сравнение original/adapted/published/revised.  
- **UI:** semantic diff, sentence diff, glossary diff.  
- **Почему важно:** при bilingual/Hebrew materials ошибки часто всплывают поздно и должны быть обратимы.

#### MR-4. Quality control for morphology / nikud / translation
- **Категория:** F / D  
- **Роль:** QC reviewer / linguist  
- **Приоритет:** P0  
- **Суть:** отдельная очередь для linguistic QA, а не общий review.  
- **UI:** focused validators by issue type.  
- **Backend:** confidence + ambiguity markers.  
- **Почему важно:** Hebrew-specific issues слишком критичны, чтобы тонуть в общем редактировании.

#### MR-5. Template-driven course package reuse
- **Категория:** C  
- **Роль:** methodist  
- **Приоритет:** P1  
- **Суть:** из одного verified package делать повторяемые course units.  
- **UI:** “save as template”, “instantiate for level/cohort”.  
- **Ценность:** масштабирование без деградации качества.

### 10.2 Вывод по методическому контуру

Если teacher workflows делают продукт удобным, то methodist/reviewer workflows делают его **масштабируемым и институционально жизнеспособным**.

---

## 11. Content and Document Workflows

### 11.1 Content Lifecycle

**Источник → Импорт → OCR/парсинг → Сегментация/выравнивание → Лингвистическое обогащение → Адаптация → Glossary/Tasks → Review → Publish → Assign → Analytics → Reuse**

Это полностью соответствует и вашим внутренним Hebrew-first technical assumptions, и внешним document-heavy практикам. Внутренние материалы прямо подчеркивают, что document pipeline, morphology layer и evaluation нельзя считать вторичными. fileciteturn3file0

### 11.2 Реальные типы контента, которые должны быть first-class objects

| Тип контента | Нужен как first-class object? | Почему |
|---|---|---|
| слово | да | словарь, SRS, morphology |
| лемма | да | Hebrew requires lemma/form distinction |
| словоформа | да | learner pain point |
| словосочетание | да | phrase learning |
| термин | да | technical/academic Hebrew |
| предложение | да | translation, grammar, feedback |
| диалог | да | speaking/listening |
| учебный текст | да | core learning unit |
| технический текст | да | specialized vertical |
| академический текст | да | advanced/assessment |
| инструкция | да | practical literacy |
| упражнение | да | pedagogical packaging |
| PDF | да | real-world source |
| таблица | да | Hebrew docs often table-heavy |
| презентация | да | teacher source input |
| изображение | да | OCR/visual language |
| аудио | да | pronunciation/listening |
| bilingual doc | да | core he↔ru mediation |
| teacher note | да | pedagogy layer |
| glossary / termbase / phrase bank | да | quality spine |

### 11.3 Почему document workflows нельзя отложить
Отраслевые и внутренние данные сходятся: сильный premium-effect появляется тогда, когда продукт умеет работать не только с “вбитым вручную текстом”, а с реальными документами и превращает их в учебный пакет. В Hebrew-среде это особенно важно из-за RTL/layout/OCR сложности. fileciteturn3file0 ([learn.microsoft.com](https://learn.microsoft.com/en-us/windows/apps/design/globalizing/design-for-bidi-text))

---

## 12. AI/NLP-Assisted Workflows

### 12.1 AI/NLP Capability Matrix

| Capability | Реально нужна? | Приоритет | Какие сценарии закрывает | Комментарий |
|---|---|---|---|---|
| document parsing | да | P0 | import, package creation | must-have |
| OCR for Hebrew | да | P1 | scans, image docs | must-have for real docs |
| tokenization/segmentation | да | P0 | text analysis | must-have |
| lemma extraction | да | P0 | student morphology | must-have |
| morphology/binyan/conjugation | да | P0 | Hebrew differentiation | must-have |
| niqqud/diacritization | да | P1 | reading/TTS/pronunciation | high-impact |
| he↔ru translation | да | P0 | explanation/adaptation | must-have |
| text simplification | да | P0 | leveled materials | must-have |
| glossary/term extraction | да | P0 | technical/teacher workflows | must-have |
| bilingual alignment | да | P0 | split view | must-have |
| exercise generation | да | P0 | teacher productivity | must-have |
| feedback generation | да | P1 | writing/checking | valuable |
| retrieval across content base | да | P0 | glossary, notes, explainability | must-have |
| confidence + source trace | да | P1 | review/QA | trust layer |
| STT | да, но не первым | P2 | speaking/listening | not launch-critical unless oral-first |
| TTS | да | P1 | pronunciation | strong Hebrew-fit |
| OCR correction assist | да | P1 | real docs | operational need |
| multimodal reasoning over images/charts | желательно | P2 | advanced docs | later |
| agentic orchestration | опционально | P3 | automation | not first release |
| autonomous content publishing | нет | avoid | — | reviewer gate must stay |

### 12.2 Human-in-the-loop rules
В вашем случае HITL — не nice-to-have, а системная необходимость:
- teacher-published materials — always human approved;
- morphology/nikud ambiguity — flagged for review;
- translation/explanation for technical domains — review by teacher/editor;
- OCR low confidence — correction step before packaging;
- exercise answer keys — review before publish.

Исследования по pedagogical GenAI и feedback в языковом обучении прямо указывают, что AI-фидбек и AI-generated support полезны, но человеческий контроль нужен для глубоких, контекстных и риторически значимых правок. ([link.springer.com](https://link.springer.com/article/10.1007/s11528-025-01100-1))

### 12.3 Вывод по AI/NLP
Для этого продукта AI нужен **не как самостоятельный “преподаватель”**, а как:
- content transformer,
- linguistic explainer,
- exercise generator,
- feedback assistant,
- retrieval layer,
- teacher co-pilot under review control.

---

## 13. UX/IA Implications

### 13.1 UX Surface Map

| Surface | Для кого | Зачем |
|---|---|---|
| Home / Goal-based onboarding | student | activation |
| Student Reading Workspace | student | core learning loop |
| Word/Form Card | student | Hebrew drilldown |
| Practice Workspace | student | tasks + SRS |
| Writing/Speaking Practice | student | productive skills |
| Teacher Authoring Studio | teacher | import/adapt/create |
| Glossary / Termbase Workbench | teacher/editor/linguist | terminology control |
| Exercise Builder | teacher | lesson packaging |
| Review Inbox | reviewer/editor | approval flow |
| Curriculum Map | methodist | level/course coherence |
| Content Library | all pro roles | reuse |
| Assignment/Cohort Panel | teacher/admin | delivery |
| Analytics Dashboard | teacher/admin | progress/usage |
| Admin Console | admin | roles, rights, policies |
| Audit / Version History | reviewer/admin | trust/compliance |

### 13.2 Где нужен какой UX-подход

| UX pattern | Где обязателен |
|---|---|
| Wizard flow | onboarding, import, first glossary creation, first assignment publish |
| Workspace/panel approach | teacher authoring, review, technical document study |
| Review workflow | all publishable AI-generated content |
| Side-by-side bilingual view | adaptation, reading, review, translation QA |
| Split view document + analysis + glossary + notes | technical/academic documents |
| Batch mode | glossary curation, review queue, content tagging, assignment generation |
| Inline edit | explanations, glossary entries, exercise items, translations |
| Audit trail | review, publication, admin, rollback |
| Quick mode | novice student, busy teacher |
| Expert mode | advanced student, reviewer, linguist |
| Teacher mode vs student mode | mandatory; one UI cannot serve both |
| Human approval gate | publish, terminology, high-risk translation |
| Explainability | reviewer, teacher, advanced student |
| Ultra-low friction UX | beginner learning loop |
| More complex professional UI | authoring/review/admin |

### 13.3 RTL/LTR design constraints
Bidirectional support — не косметика. Официальные UX-guidelines для BiDi подчеркивают необходимость mirroring layout, корректной работы с RTL/LTR mixed text, при этом numbers/URLs не зеркалятся, и не все directional icons ведут себя одинаково. Это означает, что для вашего продукта нужен **explicit bidi design system**, а не локализация “в конце”. ([learn.microsoft.com](https://learn.microsoft.com/en-us/windows/apps/design/globalizing/design-for-bidi-text))

### 13.4 Ключевой IA-вывод
Нельзя строить IA как “Lessons / Dictionary / AI Chat / Settings”.  
Нужна object-centric IA:

**Content → Linguistic Layer → Pedagogical Layer → Assignment Layer → Review Layer → Analytics Layer**

---

## 14. Capability Map

| Capability domain | Что включает |
|---|---|
| Identity & Role System | student/teacher/reviewer/admin modes |
| Content Ingestion | import, OCR, parsing, segmentation |
| Linguistic Intelligence | token, lemma, morphology, nikud, glossary |
| Bilingual Mediation | he↔ru explanation, translation, alignment |
| Pedagogical Engine | leveling, task generation, progression, assessment |
| Learning Loop Engine | personalization, SRS, weak spots, progress |
| Speech Layer | TTS, STT, pronunciation tracking |
| Authoring & Curation | templates, lesson building, termbase editing |
| Review & Governance | approval, diff, rollback, audit, confidence |
| Search & Retrieval | across texts, notes, glossaries, examples |
| Course/Assignment Ops | cohorts, publish, due dates, variants |
| Analytics & Observability | learner, cohort, content quality, AI use |
| Platform Configuration | provider policies, quotas, privacy, fallback |

---

## 15. Scenario Dependency Graph

### 15.1 Фундаментальные зависимости

**Role model**  
→ определяет modes, permissions, IA

**Content model**  
→ определяет import, split view, glossary, assignments

**Linguistic object model (token/lemma/form/phrase/term)**  
→ определяет Hebrew-specific value

**Document pipeline**  
→ определяет работу с реальными материалами

**Review/version/audit model**  
→ определяет trust

**Assignment/course model**  
→ определяет institutional use

### 15.2 Граф в упрощенном виде

`Role model`  
→ `Workspace separation`  
→ `IA / permissions / publish flow`

`Content ingestion`  
→ `Structured content package`  
→ `Glossary / adaptation / tasks / analytics`

`Morphology + lemma layer`  
→ `student comprehension / term extraction / feedback accuracy`

`Glossary / term memory`  
→ `translation quality / explanation quality / teacher reuse`

`Review + versioning`  
→ `publish safety / enterprise trust`

`Analytics + learner model`  
→ `adaptive practice / cohort insights`

---

## 16. Priority Matrix

### 16.1 По критичности для запуска
**P0 launch-critical**
- bilingual reading workspace
- morphology drilldown
- glossary/termbase
- document import/parsing
- teacher adaptation
- teacher exercise authoring
- review gate
- content library
- workspace separation by role
- assignment publish basics

**P1 very important**
- SRS
- writing feedback
- exam mode
- analytics
- OCR correction flow
- version diff/rollback
- curriculum map

**P2 important but non-blocking**
- STT speaking
- full TTS studio
- multimodal chart/image reasoning
- offline enterprise mode
- advanced admin config

**P3 future/premium-plus**
- agentic orchestration
- autonomous assistants
- XR/immersive simulations
- fully automated lesson pipelines

### 16.2 Сценарии, без которых нельзя начинать разработку
1. role stratification  
2. content object model  
3. document-to-content ingestion  
4. bilingual reading surface  
5. morphology/lemma card  
6. glossary workflow  
7. teacher authoring flow  
8. review/approval flow

### 16.3 Сценарии, без которых нельзя проектировать IA/UI
1. Student reading loop  
2. Teacher authoring studio  
3. Review inbox  
4. Content library/global vs project resources  
5. Assignment publish model  
6. RTL/BiDi design rules

### 16.4 Сценарии, без которых бессмысленно выбирать NLP-стек
1. document parsing + OCR requirements  
2. token/lemma/form object model  
3. glossary/term extraction scope  
4. alignment requirements  
5. diacritics/pronunciation requirements  
6. evaluation set design

### 16.5 Сценарии с максимальным premium-effect
1. split bilingual workspace with Hebrew drilldown  
2. teacher authoring from real document  
3. glossary-aware adaptation and explanations  
4. reviewable AI co-pilot, not black-box generation  
5. polished RTL/LTR mixed content handling

### 16.6 Что лучше отложить
- autonomous agents
- full conversational “AI teacher”
- XR/VR
- broad multimodal assistant beyond document needs
- too-early gamification complexity

### 16.7 Где высокий риск переусложнения
- trying to build LMS + authoring suite + personal tutor + full marketplace at once
- forcing one UI for all roles
- overbuilding speaking stack before text/document workflows are solved
- building agent framework before review/governance is mature

---

## 17. What Must Be Designed First

1. **Domain object model**  
   lesson, content package, text segment, token, lemma, form, term, explanation, exercise, assignment, review state.

2. **Role and mode model**  
   student / teacher / reviewer / admin.

3. **Workspace architecture**  
   student surfaces separate from professional surfaces.

4. **Content lifecycle states**  
   raw → parsed → enriched → adapted → reviewed → published → assigned → archived/reused.

5. **Trust model**  
   confidence, provenance, versioning, approval.

6. **Hebrew interaction primitives**  
   bidi rendering, niqqud display policy, token click behavior, form/lemma linkage.

Без этого любой UI-макет и любой выбор NLP-поставщика будет полурешением.

---

## 18. What Must Be Validated Before Implementation

1. Кто primary buyer и primary operator.  
2. Какой возраст/уровни обучения — adult/teen/mixed.  
3. Какие 20–30 реальных документов лягут в first corpus.  
4. Как выглядит минимальный publish workflow преподавателя.  
5. Какой уровень human review обязателен.  
6. Что считается базовой unit of learning: текст, тема, lesson, document, assignment.  
7. Нужна ли gradebook/LMS интеграция.  
8. Какие 3–5 top outcomes: reading comprehension, form recognition, vocabulary retention, assignment throughput, teacher time saved.

---

## 19. Blind Spots and Risks

### Продуктовые
- риск сделать “очень умный, но нерабочий” student chat вместо learning system;
- риск переоценить self-study и недооценить teacher ops;
- риск смешать beginner и advanced surfaces.

### UX/IA
- risk of one-size-fits-all navigation;
- risk of late RTL fixes;
- risk of hidden complexity in review/versioning.

### Linguistic/Hebrew
- morphology ambiguity;
- niqqud trust failures;
- mixed-script rendering bugs;
- technical term drift;
- weak explanations in Russian.

### Operational
- content ingestion bottlenecks;
- reviewer overload;
- ungoverned AI publishing.

### Assessment
Исследования по современной assessment redesign логике показывают, что в эпоху GenAI возрастают требования к аутентичным и менее “gameable” формам оценки; oral assessments снова рассматриваются как способ поддержать integrity, communication skills и deeper understanding. Для вашего продукта это значит, что сценарии speaking/viva/oral checking нельзя навсегда выносить в “later”, но и делать их P0 для первой итерации не обязательно. ([journals.sagepub.com](https://journals.sagepub.com/doi/10.3102/0013189X251333638))

---

## 20. Recommendations for Product Planning

1. Позиционировать продукт как **Hebrew learning and Hebrew material operations platform**, а не “AI tutor for Hebrew”.
2. Разделить roadmap на два value streams:
   - Student Learning,
   - Teacher Content Ops.
3. Ввести отдельный **technical/professional Hebrew track** как стратегическую дифференциацию.
4. Поставить teacher time saved и student comprehension gains как два равноправных North Star направления.
5. Закладывать review/governance с самого начала, а не после MVP.
6. Планировать контент как reusable assets, а не как одноразовые сессии.
7. Держать speech и agentic automation как controlled expansion, не как стартовое ядро.

---

## 21. Recommendations for UX/UI Planning

1. Desktop-first workspace architecture.
2. Separate modes, not just filters:
   - Student Mode
   - Teacher Mode
   - Review Mode
   - Admin Mode
3. Progressive disclosure:
   beginner sees simple card; expert sees full morphological analysis.
4. Student UX:
   - minimal friction,
   - one primary next step,
   - no dense professional controls.
5. Teacher UX:
   - multi-panel,
   - batch capable,
   - diff/review friendly.
6. Review UX:
   - queue,
   - severity,
   - compare versions,
   - provenance.
7. Build an explicit RTL design system before hi-fi design.
8. Default to side-by-side bilingual views in authoring and adaptation.
9. Save context aggressively: where user left off, what was highlighted, what remains in review.
10. Treat glossaries and notes as visible first-class surfaces, not hidden popups only.

---

## 22. Recommendations for NLP Stack Planning

Опираясь на ваши внутренние Hebrew-first материалы, сценарии требуют стека, в котором document pipeline, retrieval/rerank, Hebrew morphology и evaluation являются базой, а не расширением. fileciteturn3file0

### Что реально нужно стеку под сценарии
- strong document parsing/OCR for Hebrew
- robust token/lemma/form modeling
- glossary/term extraction and scope management
- alignment and controlled he↔ru explanation generation
- niqqud-aware pronunciation support
- retrieval with provenance
- review-time confidence signals
- evaluation sets by scenario

### Что вторично на старте
- fully agentic orchestration
- open-ended multimodal chat
- XR/immersive pedagogy
- autonomous publishing

### Практический NLP planning order
1. document ingestion quality  
2. linguistic object model  
3. glossary + alignment  
4. explanation/adaptation quality  
5. exercise generation  
6. learner model  
7. speech  
8. automation/orchestration

---

## 23. Suggested Iteration-0 / Discovery Backlog

| ID | Задача discovery | Зачем |
|---|---|---|
| D01 | Freeze target segments and buyer map | убрать стратегическую неоднозначность |
| D02 | Collect 30 representative Hebrew source materials | grounded scenario design |
| D03 | Build content object model draft | foundation for IA and NLP |
| D04 | Build role-mode matrix | prevent mode collapse |
| D05 | Define beginner/intermediate/advanced capability ladders | progression design |
| D06 | Define technical Hebrew vertical scope | strategic differentiation |
| D07 | Map 10 teacher weekly workflows | validate authoring/review needs |
| D08 | Map 10 student weekly workflows | validate habit loop |
| D09 | Create low-fi IA for four modes | surface architecture |
| D10 | Create bidi/RTL design ruleset | avoid late layout debt |
| D11 | Define publish/review/version states | trust layer |
| D12 | Prototype split reading workspace | prove core loop |
| D13 | Prototype teacher import→adapt→publish flow | prove content ops loop |
| D14 | Define glossary scope model: global/course/lesson/user | terminology governance |
| D15 | Define evaluation metrics by scenario | avoid vague AI success criteria |
| D16 | Create ambiguity policy for morphology/nikud | Hebrew trust |
| D17 | Define content package template | reuse |
| D18 | Design analytics schema for learner + content + AI usage | later optimization |
| D19 | Run 5 teacher interviews + 5 student interviews + 3 reviewer interviews | reality check |
| D20 | Produce first P0 UX flows and service blueprint | bridge to roadmap |

---

## 24. Final Conclusion

Системный вывод такой.

Для вашего направления нельзя начинать разработку с вопроса “какую модель поставить” или “добавлять ли speech/agents”. Сначала нужно зафиксировать **сценарный фундамент**. Этот фундамент показывает, что продукт должен уметь:

- вести русскоязычного студента через Hebrew-first learning loop;
- превращать реальные ивритские материалы в обучаемые пакеты;
- давать преподавателю не чат, а полноценный authoring workspace;
- обеспечивать reviewer-grade контроль качества;
- работать с морфологией, никудом, RTL и документами как с центральными, а не побочными сущностями.

Если свести всё к одному приоритетному принципу, он такой:

**Сначала проектируется не AI, а управляемая система работы с Hebrew-контентом и Hebrew-обучением; AI/NLP встраивается в нее как ускоритель, объяснитель, редакторский ассистент и адаптивный двигатель, но не как замена педагогической и редакторской архитектуры.**

Именно такой подход даст:
- полную карту того, что должен уметь продукт;
- ясность, какие сценарии являются фундаментом;
- понимание, какие UX/NLP решения реально нужны;
- правильный порядок проектирования и реализации;
- видимость пробелов и рисков до начала сборки.

Если нужно, следующим сообщением я превращу этот сценарный фундамент в **конкретный Discovery/Architecture blueprint**:  
**IA map + workspace tree + P0/P1 module map + service boundaries + roadmap по итерациям.**