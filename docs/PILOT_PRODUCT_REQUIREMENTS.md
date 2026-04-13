# Pilot Product Requirements

## Purpose
Этот документ фиксирует минимально достаточный product scope для UI/UX пилота.

Он отвечает на вопросы:
- что именно входит в pilot;
- что намеренно не входит;
- что считается `working pilot`;
- по каким критериям pilot можно считать пригодным для реальной продуктовой проверки.

Документ не является:
- общим vision-doc;
- roadmap на все будущие релизы;
- runtime-status документом;
- подробной screen-spec документацией.

## Product Position for Pilot
Pilot строится как browser-first educational workspace product, а не как:
- marketing-led catalog experience;
- AI-chat-first tutoring app;
- generic LMS skin;
- mobile app surrogate.

Базовая модель pilot:
- workspace-first;
- object-centric;
- role-based;
- browser-first desktop + mobile web;
- serious premium tone;
- multilingual and RTL/LTR safe.

## Working Pilot Definition
`Working pilot` означает, что система уже позволяет пройти основной учебный и governance loop на реальных объектах программы без ручных обходов логики:
- learner может продолжить обучение, открыть учебный объект, пройти контентный шаг, увидеть progress и выполнить минимум один practice/review action;
- teacher может открыть operational workspace, увидеть material/package readiness, blockers и дойти до publish-prep boundary;
- reviewer может открыть inbox, получить sufficient context, принять governance decision и понять consequence;
- shared navigation/search continuity не ломает object model;
- desktop and mobile web critical path не разваливаются на уровне layout/state/navigation;
- states, permissions and return-to-context behave predictably.

Pilot не обязан на этом этапе закрывать:
- полный Hebrew NLP runtime;
- document pipeline runtime;
- speech/provider runtime;
- full admin/policy console;
- rich institutional integrations at production scale.

## Roles In Scope

### Primary
- Learner
- Teacher
- Reviewer

### Secondary but in pilot boundary
- Course/Admin operator for minimal course/cohort/library continuity

## Modules In Scope

### P0 In Scope
- Authenticated workspace shell
- Learner home / continue learning
- Guided reading workspace
- Linguistic drilldown baseline
- Practice / SRS / feedback baseline
- Teacher home
- Teacher package workspace with publish blockers
- Reviewer home / inbox
- Reviewer bundle workspace with consequence visibility
- Shared search / deep-link continuity
- Minimal course/admin baseline needed to keep object model coherent

### P0 Support Layers In Scope
- Object-centric routing
- Role-safe permissions visibility
- Explicit UI states
- Mobile-safe critical path
- Multilingual and RTL/LTR handling
- Token-based visual system
- Reusable component model

## Out of Scope for Pilot
- autonomous AI authoring/publishing
- advanced multimodal document correction studio
- speech-first learning flows
- deep social/community product layer
- advanced peer workflows
- full semantic/vector retrieval
- full analytics productization
- full institutional policy console
- enterprise provider router UI

## Required Product Outcomes

### Learner Outcome
Пользователь быстро понимает:
- что продолжать;
- где он находится;
- что уже сделал;
- что делать дальше;
- где увидеть feedback;
- как вернуться в контекст.

### Teacher Outcome
Пользователь быстро понимает:
- какие packages готовы;
- какие blocked;
- что мешает publish-prep;
- где glossary/adaptation/task readiness;
- как перейти от material ops к reviewer handoff.

### Reviewer Outcome
Пользователь быстро понимает:
- что ждёт решения;
- какой объект рассматривается;
- какие lineage/trust cues нужны для решения;
- что будет consequence of decision.

## Pilot Success Criteria

### Product Criteria
- Pilot supports one coherent learner -> teacher -> reviewer lifecycle.
- Pilot can be demonstrated without narrative patching by operator.
- Core object hierarchy remains understandable.
- The UI no longer behaves like disconnected placeholder pages.

### UX Criteria
- Continue learning is obvious.
- Reading surface is usable on desktop and mobile web.
- Practice/review is not hidden or broken.
- Teacher/reviewer workspaces are operational, not decorative.
- Empty/loading/error/blocked states are explicit and non-deceptive.

### Delivery Criteria
- Screens are spec-driven rather than intuition-driven.
- Frontend implementation model is fixed.
- Component and token governance are ready before heavy UI buildout.
- QA has acceptance basis for pilot-critical screens.

## Non-Goals
- proving all long-term product bets;
- solving every later premium surface in pilot;
- adopting a full SPA architecture by default;
- rebuilding the whole platform around speculative integrations;
- faking premium quality through decorative redesign alone.

## Mandatory Build Boundary
Nothing moves into active pilot implementation unless it can be tied to:
- a primary role;
- a primary object;
- a real workflow step;
- explicit state behavior;
- desktop and mobile expectations.

## Dependencies
This pilot requirements doc depends on:
- `docs/UI_UX_EXECUTION_PLAN.md`
- `docs/UI_UX_BLUEPRINT_HEBREW_FIRST.md`
- `docs/UI_GOVERNANCE_STANDARD_PREMIUM_PLATFORM.md`

It must stay aligned with:
- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/EPIC_PATCH_REGISTER.md`

