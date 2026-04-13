from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class HebrewAnalysisRequest:
    text: str
    package_id: str | None = None
    text_unit_id: str | None = None


@dataclass(frozen=True)
class TokenAnalysis:
    token: str
    lemma: str | None = None
    pos: str | None = None
    morphological_features: tuple[str, ...] = ()
    ambiguity_rank: int | None = None


@dataclass(frozen=True)
class HebrewAnalysisResult:
    source_text: str
    tokens: tuple[TokenAnalysis, ...]
    provider_name: str
    trace_notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class NiqqudRequest:
    text: str
    package_id: str | None = None


@dataclass(frozen=True)
class NiqqudResult:
    source_text: str
    diacritized_text: str
    provider_name: str
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class AmbiguityTrace:
    source_text: str
    ambiguity_notes: tuple[str, ...] = field(default_factory=tuple)
    provider_name: str = "unknown"


class MorphologyAnalyzer(Protocol):
    def analyze(self, request: HebrewAnalysisRequest) -> HebrewAnalysisResult: ...


class NiqqudService(Protocol):
    def apply_niqqud(self, request: NiqqudRequest) -> NiqqudResult: ...


class AmbiguityResolver(Protocol):
    def build_trace(self, request: HebrewAnalysisRequest) -> AmbiguityTrace: ...
