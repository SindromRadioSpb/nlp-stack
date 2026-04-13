from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.hebrew_nlp import (
    AmbiguityTrace,
    HebrewAnalysisRequest,
    HebrewAnalysisResult,
    NiqqudRequest,
    NiqqudResult,
)
from app.contracts.runtime_capabilities import CapabilityFamily


class DictaHebrewNlpAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="dicta",
        family=CapabilityFamily.HEBREW_NLP,
        maturity="lab / controlled adapter",
        optional_dependency_group="nlp",
        notes="Prep-only Dicta/DictaLM adapter skeleton.",
    )

    def analyze(self, request: HebrewAnalysisRequest) -> HebrewAnalysisResult:
        raise RuntimeError("DictaHebrewNlpAdapter is prep-only and not runtime-active.")

    def apply_niqqud(self, request: NiqqudRequest) -> NiqqudResult:
        raise RuntimeError("DictaHebrewNlpAdapter is prep-only and not runtime-active.")

    def build_trace(self, request: HebrewAnalysisRequest) -> AmbiguityTrace:
        raise RuntimeError("DictaHebrewNlpAdapter is prep-only and not runtime-active.")
