from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.retrieval_semantic import RerankRequest, RerankResult
from app.contracts.runtime_capabilities import CapabilityFamily


class TransformersRerankerAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="transformers_reranker",
        family=CapabilityFamily.RETRIEVAL_SEMANTIC,
        maturity="lab / controlled adapter",
        optional_dependency_group="retrieval",
        notes="Prep-only reranker adapter skeleton.",
    )

    def rerank(self, request: RerankRequest) -> RerankResult:
        raise RuntimeError(
            "TransformersRerankerAdapter is prep-only and not runtime-active."
        )
