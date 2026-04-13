from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.document_pipeline import (
    AlignmentRequest,
    AlignmentResult,
    DocumentIngestionRequest,
    IngestedDocument,
)
from app.contracts.runtime_capabilities import CapabilityFamily


class DoclingDocumentAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="docling",
        family=CapabilityFamily.DOCUMENT_PIPELINE,
        maturity="dependent next",
        optional_dependency_group="pipeline",
        notes="Prep-only Docling adapter skeleton.",
    )

    def ingest(self, request: DocumentIngestionRequest) -> IngestedDocument:
        raise RuntimeError(
            "DoclingDocumentAdapter is prep-only and not runtime-active."
        )

    def align(self, request: AlignmentRequest) -> AlignmentResult:
        raise RuntimeError(
            "DoclingDocumentAdapter is prep-only and not runtime-active."
        )
