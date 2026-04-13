from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class TranscriptionRequest:
    audio_uri: str
    language_hint: str = "he"


@dataclass(frozen=True)
class TranscriptionResult:
    transcript: str
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SynthesisRequest:
    text: str
    voice_id: str | None = None


@dataclass(frozen=True)
class SynthesisResult:
    audio_uri: str
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class PronunciationAssessmentRequest:
    reference_text: str
    audio_uri: str


@dataclass(frozen=True)
class PronunciationAssessmentResult:
    provider_name: str
    feedback_notes: tuple[str, ...] = field(default_factory=tuple)


class SpeechRecognizer(Protocol):
    def transcribe(self, request: TranscriptionRequest) -> TranscriptionResult: ...


class SpeechSynthesizer(Protocol):
    def synthesize(self, request: SynthesisRequest) -> SynthesisResult: ...


class PronunciationAssessor(Protocol):
    def assess(
        self,
        request: PronunciationAssessmentRequest,
    ) -> PronunciationAssessmentResult: ...
