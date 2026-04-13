from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.document_pipeline import OcrRequest, OcrResult
from app.contracts.runtime_capabilities import CapabilityFamily


class SuryaDocumentAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="surya",
        family=CapabilityFamily.DOCUMENT_PIPELINE,
        maturity="lab / controlled adapter",
        optional_dependency_group="pipeline",
        notes="Prep-only Surya OCR/layout adapter skeleton.",
    )

    def extract_text(self, request: OcrRequest) -> OcrResult:
        raise RuntimeError("SuryaDocumentAdapter is prep-only and not runtime-active.")
