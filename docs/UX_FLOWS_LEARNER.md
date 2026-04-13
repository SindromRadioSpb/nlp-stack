# UX Flows — Learner

## Purpose
Этот документ фиксирует pilot-critical learner flows на уровне задач, а не модулей.

## Flow 1 — Continue Learning
1. Learner opens authenticated product.
2. System shows current package / due review / recent feedback priorities.
3. Learner chooses `continue learning`.
4. System opens the correct `LessonPackage` and restores meaningful context.
5. Learner sees progress and next action without extra navigation.

### Failure conditions
- no current package
- current package blocked/unavailable
- stale resume pointer

### Acceptance
- learner can resume in one action;
- learner understands why resume is blocked if blocked.

## Flow 2 — Guided Reading to Drilldown
1. Learner opens reading workspace.
2. Learner reads current section.
3. Learner opens linguistic support for token/lemma/glossary context.
4. Support opens without ejecting learner from reading context.
5. Learner returns to reading flow and continues.

### Acceptance
- drilldown is context-preserving;
- reading remains primary surface.

## Flow 3 — Reading to Practice / Review
1. Learner reaches linked task or due review.
2. Learner opens practice/review surface.
3. Learner submits answer or review action.
4. Learner gets status/feedback.
5. Learner returns to package or next due item.

### Acceptance
- transition is explicit;
- return-to-context path is visible;
- feedback is not buried.

## Flow 4 — Feedback Return
1. Learner sees recent feedback on home or after submission.
2. Learner opens feedback.
3. Learner understands outcome and next step.
4. Learner can return to the exact relevant object.

### Acceptance
- feedback is actionable;
- next step is visible.

## Flow 5 — Mobile Resume
1. Learner opens product on phone.
2. Continue-learning path remains visible without desktop-only controls.
3. Reading and review remain usable on phone.
4. Learner can finish the critical path without forced desktop fallback.

### Acceptance
- mobile flow preserves the same task outcome as desktop.

