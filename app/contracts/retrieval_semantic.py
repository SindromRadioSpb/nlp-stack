from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class EmbeddingRequest:
    texts: tuple[str, ...]
    task_hint: str = "retrieval"


@dataclass(frozen=True)
class EmbeddingResult:
    vector_count: int
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class RerankRequest:
    query: str
    candidates: tuple[str, ...]


@dataclass(frozen=True)
class RerankResult:
    ranked_candidates: tuple[str, ...]
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


class EmbeddingProvider(Protocol):
    def embed(self, request: EmbeddingRequest) -> EmbeddingResult: ...


class Reranker(Protocol):
    def rerank(self, request: RerankRequest) -> RerankResult: ...
