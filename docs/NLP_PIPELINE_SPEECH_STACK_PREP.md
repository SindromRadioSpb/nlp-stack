# NLP / Pipeline / Speech Stack Prep — Controlled Adapter Layer

## Purpose
Этот документ фиксирует controlled prep layer для будущих runtime families:
- Hebrew NLP
- Document Pipeline
- Speech / Audio
- Semantic Retrieval
- Integration Adapters

Документ описывает:
- canonical stack direction;
- adapter families;
- capability flags;
- optional dependency groups;
- prep-only status semantics.

Он не означает, что перечисленные stacks уже активированы в current mainline runtime.

## Boundary
Этот prep layer существует, чтобы:
- дать будущим UI/UX and service modules стабильные technical targets;
- подготовить optional dependencies и adapter paths;
- не смешивать current trustworthy shell с future runtime activation.

Current rule:
- все capability families стартуют как `prep_only`;
- current app startup не должен зависеть от них;
- current endpoints/services не должны silently activate them.

## Capability Status Semantics
| Status | Meaning |
|---|---|
| `disabled` | family intentionally off |
| `prep_only` | contracts and adapter skeletons exist, but runtime is not active |
| `adapter_ready` | adapter wiring is available for controlled local experimentation |
| `runtime_active` | family is truly active in mainline runtime |

## Hebrew NLP Stack Family
Primary direction:
- `Dicta / DictaLM 3.0` as future Hebrew runtime adapter family
- `YAP / HebPipe` as morphology-oriented family

Prep-layer purpose:
- lock adapter contracts for morphology, lemma, niqqud and ambiguity trace
- give UI blueprint and future services stable targets
- keep current operational trust markers separate from future linguistic confidence layer

Current status:
- `prep_only`

## Document Pipeline Stack Family
Primary direction:
- `Docling` as primary document conversion prep candidate
- `Surya` + `Tesseract` as OCR/layout fallback family

Prep-layer purpose:
- define ingestion, OCR, alignment and package materialization contracts
- prepare future document pipeline surfaces without changing current runtime boundary

Current status:
- `prep_only`

## Speech Stack Family
Primary direction:
- `faster-whisper` as practical STT baseline
- `ivrit.ai` as future Hebrew speech adapter family
- TTS layer stays adapter-based for now

Prep-layer purpose:
- define transcription, synthesis and pronunciation-support contracts
- keep future listening/speaking surfaces architecturally grounded without activating speech runtime

Current status:
- `prep_only`

## Retrieval Semantic Stack Family
Primary direction:
- embeddings + reranker as future semantic retrieval layer
- kept separate from current deterministic lexical search baseline

Prep-layer purpose:
- provide future embedding/reranker contracts
- avoid conflating lexical retrieval already in runtime with future semantic retrieval depth

Current status:
- `prep_only`

## Integration Adapter Stack Family
Primary direction:
- YouTube structured asset
- LTI 1.3
- xAPI
- Caliper
- Padlet extension
- Google Classroom adapter later

Prep-layer purpose:
- lock provider contract shapes
- keep extension surfaces from becoming source of truth
- support future roadmap implementation without early vendor coupling

Current status:
- `prep_only`

## Optional Dependency Groups
The repo now uses optional requirement groups in `requirements/`:
- `requirements/nlp.txt`
- `requirements/pipeline.txt`
- `requirements/speech.txt`
- `requirements/retrieval.txt`
- `requirements/integrations.txt`
- `requirements/lab-all.txt`

Install examples:
```powershell
pip install -r requirements\nlp.txt
pip install -r requirements\pipeline.txt
pip install -r requirements\speech.txt
pip install -r requirements\retrieval.txt
pip install -r requirements\integrations.txt
```

These groups are prep-only helpers. Installing them does not mean the corresponding family is active.

## Capability Environment Flags
The following environment flags control prep-layer semantics:
- `APP_CAP_HEBREW_NLP`
- `APP_CAP_DOCUMENT_PIPELINE`
- `APP_CAP_SPEECH`
- `APP_CAP_RETRIEVAL_SEMANTIC`
- `APP_CAP_INTEGRATIONS`

Allowed values:
- `disabled`
- `prep_only`
- `adapter_ready`
- `runtime_active`

Current recommended defaults:
- `prep_only` for every future family

## Recommended Technology Directions
| Family | Preferred Direction | Notes |
|---|---|---|
| Hebrew NLP | Dicta / DictaLM 3.0, YAP / HebPipe | Do not reduce Hebrew morphology to generic LLM prompting |
| Document Pipeline | Docling, Surya, Tesseract | Keep OCR/layout fallback separate from package truth |
| Speech | faster-whisper, ivrit.ai | Future speech surfaces only after reading/document core maturity |
| Serving | vLLM | Preferred later serving direction over older generic serving paths |
| Semantic Retrieval | embeddings + reranker | Separate from current lexical baseline |
| Integrations | LTI 1.3, xAPI, Caliper, YouTube, H5P-inspired model, Padlet, Classroom later | Extensions, not source of truth |

## Prep Smoke
Prep-layer verification path:
```powershell
.\scripts\stack_prep_smoke.ps1
```

What it checks:
- contracts import
- adapter modules import
- capability snapshot values
- no family is accidentally `runtime_active`

It must remain safe to run on a base install where optional groups are not fully installed.

## Non-Goals
- no model downloads
- no provider startup
- no network calls
- no hidden runtime activation
- no change to current mainline execution order
