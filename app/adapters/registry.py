from __future__ import annotations

from dataclasses import dataclass

from app.contracts.runtime_capabilities import CapabilityFamily


@dataclass(frozen=True)
class AdapterDescriptor:
    adapter_id: str
    family: CapabilityFamily
    maturity: str
    optional_dependency_group: str
    notes: str


ADAPTER_REGISTRY: tuple[AdapterDescriptor, ...] = (
    AdapterDescriptor(
        adapter_id="dicta",
        family=CapabilityFamily.HEBREW_NLP,
        maturity="lab / controlled adapter",
        optional_dependency_group="nlp",
        notes="Future Hebrew NLP adapter family for morphology and niqqud flows.",
    ),
    AdapterDescriptor(
        adapter_id="yap",
        family=CapabilityFamily.HEBREW_NLP,
        maturity="lab / controlled adapter",
        optional_dependency_group="nlp",
        notes="Morphology-oriented Hebrew parser family; packaging may remain external.",
    ),
    AdapterDescriptor(
        adapter_id="docling",
        family=CapabilityFamily.DOCUMENT_PIPELINE,
        maturity="dependent next",
        optional_dependency_group="pipeline",
        notes="Primary document conversion prep candidate.",
    ),
    AdapterDescriptor(
        adapter_id="surya",
        family=CapabilityFamily.DOCUMENT_PIPELINE,
        maturity="lab / controlled adapter",
        optional_dependency_group="pipeline",
        notes="OCR/layout fallback family; packaging may remain environment-specific.",
    ),
    AdapterDescriptor(
        adapter_id="tesseract",
        family=CapabilityFamily.DOCUMENT_PIPELINE,
        maturity="dependent next",
        optional_dependency_group="pipeline",
        notes="OCR fallback via local installation.",
    ),
    AdapterDescriptor(
        adapter_id="faster_whisper",
        family=CapabilityFamily.SPEECH,
        maturity="dependent next",
        optional_dependency_group="speech",
        notes="Primary STT prep baseline for later speech surfaces.",
    ),
    AdapterDescriptor(
        adapter_id="ivrit_ai",
        family=CapabilityFamily.SPEECH,
        maturity="lab / controlled adapter",
        optional_dependency_group="speech",
        notes="Future Hebrew speech adapter family.",
    ),
    AdapterDescriptor(
        adapter_id="sentence_transformers",
        family=CapabilityFamily.RETRIEVAL_SEMANTIC,
        maturity="dependent next",
        optional_dependency_group="retrieval",
        notes="Embeddings baseline for semantic retrieval prep.",
    ),
    AdapterDescriptor(
        adapter_id="transformers_reranker",
        family=CapabilityFamily.RETRIEVAL_SEMANTIC,
        maturity="lab / controlled adapter",
        optional_dependency_group="retrieval",
        notes="Reranker prep path without mainline activation.",
    ),
    AdapterDescriptor(
        adapter_id="youtube",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Structured learning asset adapter family.",
    ),
    AdapterDescriptor(
        adapter_id="lti",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Baseline interoperability adapter family.",
    ),
    AdapterDescriptor(
        adapter_id="xapi",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Telemetry export adapter family.",
    ),
    AdapterDescriptor(
        adapter_id="caliper",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Institutional analytics export adapter family.",
    ),
    AdapterDescriptor(
        adapter_id="padlet",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Collaborative extension adapter family; never source of truth.",
    ),
    AdapterDescriptor(
        adapter_id="google_classroom",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="later runtime track",
        optional_dependency_group="integrations",
        notes="Institutional adapter family for later roadmap stage.",
    ),
)
