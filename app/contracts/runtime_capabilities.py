from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from app.config import Settings


class CapabilityFamily(str, Enum):
    HEBREW_NLP = "hebrew_nlp"
    DOCUMENT_PIPELINE = "document_pipeline"
    SPEECH = "speech"
    RETRIEVAL_SEMANTIC = "retrieval_semantic"
    INTEGRATIONS = "integration_adapters"


class CapabilityStatus(str, Enum):
    DISABLED = "disabled"
    PREP_ONLY = "prep_only"
    ADAPTER_READY = "adapter_ready"
    RUNTIME_ACTIVE = "runtime_active"


@dataclass(frozen=True)
class RuntimeCapability:
    family: CapabilityFamily
    status: CapabilityStatus
    preferred_adapter: str
    docs_ref: str

    @property
    def is_runtime_active(self) -> bool:
        return self.status == CapabilityStatus.RUNTIME_ACTIVE


@dataclass(frozen=True)
class RuntimeCapabilitySnapshot:
    capabilities: tuple[RuntimeCapability, ...]

    def by_family(self, family: CapabilityFamily) -> RuntimeCapability:
        for capability in self.capabilities:
            if capability.family == family:
                return capability
        raise KeyError(f"Unknown capability family: {family}")


def build_runtime_capability_snapshot(settings: Settings) -> RuntimeCapabilitySnapshot:
    app_settings = settings.app
    return RuntimeCapabilitySnapshot(
        capabilities=(
            RuntimeCapability(
                family=CapabilityFamily.HEBREW_NLP,
                status=CapabilityStatus(app_settings.cap_hebrew_nlp),
                preferred_adapter=app_settings.hebrew_nlp_adapter,
                docs_ref="docs/NLP_PIPELINE_SPEECH_STACK_PREP.md#hebrew-nlp-stack-family",
            ),
            RuntimeCapability(
                family=CapabilityFamily.DOCUMENT_PIPELINE,
                status=CapabilityStatus(app_settings.cap_document_pipeline),
                preferred_adapter=app_settings.document_pipeline_adapter,
                docs_ref="docs/NLP_PIPELINE_SPEECH_STACK_PREP.md#document-pipeline-stack-family",
            ),
            RuntimeCapability(
                family=CapabilityFamily.SPEECH,
                status=CapabilityStatus(app_settings.cap_speech),
                preferred_adapter=app_settings.speech_stt_adapter,
                docs_ref="docs/NLP_PIPELINE_SPEECH_STACK_PREP.md#speech-stack-family",
            ),
            RuntimeCapability(
                family=CapabilityFamily.RETRIEVAL_SEMANTIC,
                status=CapabilityStatus(app_settings.cap_retrieval_semantic),
                preferred_adapter=app_settings.retrieval_semantic_adapter,
                docs_ref="docs/NLP_PIPELINE_SPEECH_STACK_PREP.md#retrieval-semantic-stack-family",
            ),
            RuntimeCapability(
                family=CapabilityFamily.INTEGRATIONS,
                status=CapabilityStatus(app_settings.cap_integrations),
                preferred_adapter=app_settings.integration_adapter_mode,
                docs_ref="docs/NLP_PIPELINE_SPEECH_STACK_PREP.md#integration-adapter-stack-family",
            ),
        )
    )
