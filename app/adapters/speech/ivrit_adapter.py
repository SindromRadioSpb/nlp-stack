from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.runtime_capabilities import CapabilityFamily
from app.contracts.speech_runtime import TranscriptionRequest, TranscriptionResult


class IvritSpeechAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="ivrit_ai",
        family=CapabilityFamily.SPEECH,
        maturity="lab / controlled adapter",
        optional_dependency_group="speech",
        notes="Prep-only ivrit.ai adapter skeleton.",
    )

    def transcribe(self, request: TranscriptionRequest) -> TranscriptionResult:
        raise RuntimeError("IvritSpeechAdapter is prep-only and not runtime-active.")
