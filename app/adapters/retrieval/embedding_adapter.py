from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.retrieval_semantic import EmbeddingRequest, EmbeddingResult
from app.contracts.runtime_capabilities import CapabilityFamily


class SentenceTransformersEmbeddingAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="sentence_transformers",
        family=CapabilityFamily.RETRIEVAL_SEMANTIC,
        maturity="dependent next",
        optional_dependency_group="retrieval",
        notes="Prep-only sentence-transformers embedding adapter skeleton.",
    )

    def embed(self, request: EmbeddingRequest) -> EmbeddingResult:
        raise RuntimeError(
            "SentenceTransformersEmbeddingAdapter is prep-only and not runtime-active."
        )
