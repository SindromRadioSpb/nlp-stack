# UI Acceptance Criteria — Pilot

## Purpose
Этот документ задаёт acceptance basis для design, frontend и QA на pilot-critical screens.

## Global Acceptance Rules
- every pilot screen has desktop and mobile acceptance;
- every pilot screen has explicit state acceptance;
- every pilot screen respects role boundary;
- every pilot screen respects multilingual/RTL rules where relevant;
- no screen is accepted only by visual impression.

## Screen Acceptance Matrix
| Screen | Minimum acceptance |
|---|---|
| Learner Home | continue learning visible, due work visible, blocked state explicit, mobile path preserved |
| Guided Reading | readable content, progress visible, drilldown preserves context, blocked/unavailable states explicit |
| Practice / Review | clear prompt, submit path works, feedback visible, retry/recovery explicit |
| Teacher Home | package queue operational, blockers visible, ready-for-review path clear |
| Teacher Package Workspace | blocker panel explicit, package identity stable, publish-prep boundary visible |
| Reviewer Inbox | queue readable, empty inbox honest, item priority visible |
| Reviewer Bundle Workspace | lineage/trust/consequence visible before decision |
| Shared Search | query/filter/result/deep-link path works, no-result state honest |
| Course/Admin Workspace | operational relation visible, blocked status not hidden |

## Role Boundary Acceptance
- learner screens must not expose teacher/reviewer/admin authority controls;
- teacher screens must not expose reviewer decision controls;
- reviewer screens must not collapse into teacher editing surface;
- admin/course screens must not leak unrelated learner deep workflow clutter.

## Mobile Acceptance
- continue learning works on phone;
- guided reading is readable on phone;
- practice submission is usable on phone;
- teacher can inspect blockers on phone;
- reviewer can inspect and decide on phone, even if density is reduced.

## State Acceptance
- loading does not erase context;
- empty state explains meaning;
- blocked state explains reason;
- error state offers recovery where appropriate;
- stale state is explicit;
- autosave status is visible where editing exists;
- partial failure is not hidden.

## Accessibility Acceptance
- keyboard path exists for complex interactive screens;
- focus remains visible;
- semantics support headings/regions/forms;
- status and blockers are not color-only.

## RTL/LTR Acceptance
- mixed Hebrew/Russian/English text does not visually break layout;
- breadcrumbs, filters, forms and result lists keep coherent direction;
- token/drilldown/readability remains stable with real Hebrew content.

## Final Acceptance Rule
Pilot screen is not accepted until:
- its screen spec exists;
- its flow coverage exists;
- its component usage is compliant;
- its states are compliant;
- its mobile behavior is confirmed;
- its role boundary is confirmed.

