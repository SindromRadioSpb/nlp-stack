# AI / NLP Modernization Track — Parallel Lab, Not Mainline Runtime

## Purpose
Этот документ фиксирует modernization recommendations как controlled lab/PoC track и не даёт спутать их с текущим mainline execution horizon.

Он дополняет:
- `README.md` и `docs/ROADMAP.md`, где описан основной delivery horizon;
- `docs/GAP_ANALYSIS.md`, где зафиксированы current gaps;
- `docs/EPIC_PATCH_REGISTER.md`, где управляется mainline execution.

## Current Mainline Execution Horizon
Сейчас mainline остаётся таким:
- trustworthy FastAPI shell;
- role-based student/teacher/reviewer surfaces;
- SRS queue baseline;
- cross-role lifecycle visibility;
- surface hardening;
- operational provenance/confidence;
- behavioural regression expansion;
- service continuity hardening;
- repeatable merge gate and manual QA seed path.

Это сознательно означает:
- не активировать Hebrew NLP runtime в mainline;
- не активировать document pipeline runtime в mainline;
- не активировать speech/provider router runtime в mainline.

## Parallel Lab / PoC Track
Ниже workstreams, которые можно готовить параллельно как lab/prep, но не включать в текущий runtime perimeter без дополнительных preconditions.

Code-level prep note:
- repo now contains prep-only adapter contracts and skeletons under `app/contracts/` and `app/adapters/`;
- capability flags and optional dependency groups are part of this prep layer;
- this still does not mean runtime activation.

### Replace Now (lab / prep)
- **Evaluation / trace groundwork**
  Нужен как подготовка к EP-009, но не как dashboard feature.
- **Embeddings + reranker**
  Нужны как retrieval lab-track, а не как mainline runtime contract.
- **Docling-based document conversion**
  Рассматривать как ingestion prep-track, а не как текущую document runtime boundary.

### Pilot First (lab / prep)
- **Surya + Tesseract fallback**
  Проверять как OCR pilot с quality gates и deterministic corpora.
- **HebPipe / YAP**
  Проверять как Hebrew morphology pilot, не смешивая с current operational confidence layer.
- **faster-whisper + ivrit.ai**
  Проверять как speech recognition pilot после trustworthy shell и before speech activation.
- **DictaLM 3.0 via vLLM/TGI**
  Рассматривать как controlled model-serving pilot с observability и budget constraints.

### Keep Existing for Mainline
- current server-rendered workspace delivery;
- current review/version/audit spine;
- current package-centric content model;
- current service-first and API-truth-first execution order;
- current operational confidence/provenance semantics.

### Avoid in Current Production Path
- MCP/tool-heavy agent expansion без security hardening и evaluation discipline;
- faux-AI confidence scores в teacher/reviewer/student shells;
- фронтранг Hebrew NLP runtime раньше trustworthy shell maturity;
- document runtime rollout без deterministic QA and golden evidence.

## Why This Track Stays Outside Current Runtime Boundary
- current mainline ещё усиливает service continuity and premium trust surfaces;
- operational confidence layer уже существует и не должна быть смешана с future Hebrew NLP confidence;
- document/speech/provider work требует отдельной observability, evaluation and security discipline;
- early activation сломает execution focus и снова создаст drift между shells и runtime truth.

## Preconditions Before Activating EP-007 / EP-008 / EP-011
Нельзя активировать runtime expansion раньше, чем одновременно выполнены:
1. workspace-facing service continuity не имеет явных orchestration gaps.
2. merge ritual и migration discipline работают как repeatable gate.
3. deterministic manual QA fixtures и regression suites зелёные.
4. operational confidence/provenance surfaces закрывают trust-sensitive shell paths.
5. evaluation/evidence groundwork готово к golden-scenario discipline.

## Suggested Pilots
| Pilot | Scope | Why later than mainline |
|---|---|---|
| Embeddings + reranker | retrieval relevance lab | Сначала нужен trustworthy content/review spine. |
| Docling | document conversion lab | Сначала нужна stable package lifecycle boundary. |
| Surya + Tesseract fallback | OCR lab | Нужны deterministic corpora и eval gates. |
| HebPipe / YAP | Hebrew morphology lab | Нельзя смешивать runtime morphology confidence с current operational confidence. |
| faster-whisper + ivrit.ai | speech lab | Speech surfaces позже current workspace horizon. |
| DictaLM 3.0 via vLLM/TGI | controlled serving lab | Нужны quotas, traces, security hardening и eval discipline. |

## Prep Layer in Repository
The following repo assets now formalize this track without activating it:
- `docs/NLP_PIPELINE_SPEECH_STACK_PREP.md`
- `app/contracts/*`
- `app/adapters/*`
- `requirements/nlp.txt`
- `requirements/pipeline.txt`
- `requirements/speech.txt`
- `requirements/retrieval.txt`
- `requirements/integrations.txt`
- `scripts/stack_prep_smoke.ps1`

Interpretation rule:
- `prep_only` means the family is shaped and importable;
- it does not mean the family is available in current app runtime.

## Security Caveat for MCP / Tool Ecosystems
- tool-heavy orchestration нельзя включать в mainline до explicit security hardening;
- external tool ecosystems требуют traceability, allowlists, policy boundaries и evaluation discipline;
- current repo должен оставаться predictable application shell, а не uncontrolled agent runtime.

## Decision Rule
Trustworthy shell first, premium AI runtime later.

Это правило означает:
- сначала deterministic application behaviour;
- затем measurable trust and evidence;
- только потом Hebrew NLP, document runtime, speech and provider expansion.
