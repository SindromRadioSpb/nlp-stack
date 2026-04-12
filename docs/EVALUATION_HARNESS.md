# Evaluation Harness — Current Mainline Preparation Slice

## Purpose
`docs/EVALUATION_HARNESS.md` фиксирует текущий evaluation baseline как **prep slice**, а не как заявление о fully active Hebrew runtime evaluation.

Этот документ нужен, чтобы:
- current mainline имел measurable evidence discipline;
- evaluation runs были повторяемыми и трассируемыми;
- future Hebrew NLP/document/speech quality gates не смешивались с текущим shell baseline.

## Current Scope
Реализовано сейчас:
- evaluation run ledger через `api/v1/evaluation.py` и `app/services/evaluation_service.py`;
- deterministic suites:
  - `retrieval_current_mainline`
  - `workspace_current_mainline`
  - `review_publish_current_mainline`
  - aggregate `current_mainline`
- report artifacts в `artifacts/eval/`;
- local/CI smoke path через `.\scripts\evaluation_smoke.ps1` и `.\scripts\quality_gate.ps1`.

Не реализовано сейчас:
- morphology confidence quality;
- OCR reading-order quality;
- nikud quality;
- document extraction fidelity;
- speech/provider runtime evaluation.

## Canonical Commands
```powershell
.\scripts\seed_search_manual_qa.ps1
python .\scripts\run_eval_suite.py --suite current_mainline
.\scripts\evaluation_smoke.ps1
```

## Suites
| Suite | Component | Manifest | Golden Registry | What it measures |
|---|---|---|---|---|
| `retrieval_current_mainline` | `search_boundary` | `eval/manifests/retrieval_current_mainline.yaml` | `eval/goldens/retrieval/current_mainline.jsonl` | deterministic retrieval precision@1 over current role-safe search surface |
| `workspace_current_mainline` | `role_workspaces` | `eval/manifests/workspace_current_mainline.yaml` | `eval/goldens/workspace/current_mainline.jsonl` | blocked/missing distinction and honest workspace semantics |
| `review_publish_current_mainline` | `governance_spine` | `eval/manifests/review_publish_current_mainline.yaml` | `eval/goldens/review_publish/current_mainline.jsonl` | review/publish integrity and governance evidence visibility |
| `current_mainline` | `trustworthy_shell_workspace_baseline` | aggregate | aggregate | combined evidence over retrieval + workspace + governance |

## Ledger Semantics
- `evaluation_run.eval_suite` stores suite name.
- `evaluation_run.status` stores current run status.
- `evaluation_run.summary_json` stores:
  - `target_component`
  - `dataset_manifest`
  - `metrics`
  - `report_artifact_path`
  - `trace_ids`
  - `commit_ref`
  - `build_ref`

Это сознательно prep-layer решение: current schema остаётся минимальной, а richer runtime adapters будут расширять ledger only when future tracks activate.

## Status Boundary
- `EP-009` **не считается fully closed**.
- Current state: preparation slice implemented and runtime-verified for current mainline.
- Future activation depends on:
  - `EP-007` Hebrew NLP Core Runtime
  - `EP-008` Document Pipeline Runtime
  - later `EP-011` speech/provider runtime

## Ongoing Rule
Нельзя трактовать green current-mainline evaluation smoke как доказательство того, что Hebrew runtime already works.

Правильная формулировка:
- current shell, retrieval and governance baseline are measurable now;
- future Hebrew runtime quality gates have adapter slots, but remain inactive until runtime tracks are implemented.
