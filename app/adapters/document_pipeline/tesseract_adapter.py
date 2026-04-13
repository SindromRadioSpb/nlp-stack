from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.document_pipeline import OcrRequest, OcrResult
from app.contracts.runtime_capabilities import CapabilityFamily


class TesseractDocumentAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="tesseract",
        family=CapabilityFamily.DOCUMENT_PIPELINE,
        maturity="dependent next",
        optional_dependency_group="pipeline",
        notes="Prep-only Tesseract OCR adapter skeleton.",
    )

    def extract_text(self, request: OcrRequest) -> OcrResult:
        raise RuntimeError(
            "TesseractDocumentAdapter is prep-only and not runtime-active."
        )
