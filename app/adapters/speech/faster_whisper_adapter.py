from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.runtime_capabilities import CapabilityFamily
from app.contracts.speech_runtime import TranscriptionRequest, TranscriptionResult


class FasterWhisperSpeechAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="faster_whisper",
        family=CapabilityFamily.SPEECH,
        maturity="dependent next",
        optional_dependency_group="speech",
        notes="Prep-only faster-whisper adapter skeleton.",
    )

    def transcribe(self, request: TranscriptionRequest) -> TranscriptionResult:
        raise RuntimeError(
            "FasterWhisperSpeechAdapter is prep-only and not runtime-active."
        )
