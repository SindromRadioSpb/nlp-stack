from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class DocumentIngestionRequest:
    source_uri: str
    source_kind: str
    actor_id: str


@dataclass(frozen=True)
class IngestedDocument:
    source_uri: str
    extracted_text: str
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class OcrRequest:
    source_uri: str
    language_hint: str = "he"


@dataclass(frozen=True)
class OcrResult:
    source_uri: str
    text: str
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class AlignmentRequest:
    source_text: str
    normalized_text: str


@dataclass(frozen=True)
class AlignmentResult:
    source_text: str
    aligned_segments: tuple[str, ...]
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


class DocumentIngestionService(Protocol):
    def ingest(self, request: DocumentIngestionRequest) -> IngestedDocument: ...


class OcrService(Protocol):
    def extract_text(self, request: OcrRequest) -> OcrResult: ...


class AlignmentService(Protocol):
    def align(self, request: AlignmentRequest) -> AlignmentResult: ...
