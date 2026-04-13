from __future__ import annotations

import sys
import importlib
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


MODULES_TO_IMPORT = (
    "app.contracts.hebrew_nlp",
    "app.contracts.document_pipeline",
    "app.contracts.speech_runtime",
    "app.contracts.retrieval_semantic",
    "app.contracts.integration_adapters",
    "app.adapters.hebrew_nlp.dicta_adapter",
    "app.adapters.hebrew_nlp.yap_adapter",
    "app.adapters.document_pipeline.docling_adapter",
    "app.adapters.document_pipeline.surya_adapter",
    "app.adapters.document_pipeline.tesseract_adapter",
    "app.adapters.speech.faster_whisper_adapter",
    "app.adapters.speech.ivrit_adapter",
    "app.adapters.retrieval.embedding_adapter",
    "app.adapters.retrieval.reranker_adapter",
    "app.adapters.integrations.youtube_adapter",
    "app.adapters.integrations.lti_adapter",
    "app.adapters.integrations.xapi_adapter",
    "app.adapters.integrations.caliper_adapter",
    "app.adapters.integrations.padlet_adapter",
    "app.adapters.integrations.classroom_adapter",
)


def main() -> int:
    from app.adapters.registry import ADAPTER_REGISTRY
    from app.config import get_settings
    from app.contracts.runtime_capabilities import (
        CapabilityStatus,
        build_runtime_capability_snapshot,
    )

    imported_modules: list[str] = []
    for module_name in MODULES_TO_IMPORT:
        importlib.import_module(module_name)
        imported_modules.append(module_name)

    snapshot = build_runtime_capability_snapshot(get_settings())
    active_families = [
        capability.family.value
        for capability in snapshot.capabilities
        if capability.status == CapabilityStatus.RUNTIME_ACTIVE
    ]
    if active_families:
        raise SystemExit(
            f"Stack prep smoke failed: unexpected runtime-active families {active_families}"
        )

    result = {
        "imported_modules": imported_modules,
        "capabilities": [
            {
                "family": capability.family.value,
                "status": capability.status.value,
                "preferred_adapter": capability.preferred_adapter,
            }
            for capability in snapshot.capabilities
        ],
        "adapter_count": len(ADAPTER_REGISTRY),
    }
    artifacts_dir = Path("artifacts/stack-prep")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    output_path = artifacts_dir / "stack_prep_smoke.json"
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(output_path.as_posix())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
