from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.integration_adapters import (
    CollaborationLinkRequest,
    CollaborationLinkResult,
)
from app.contracts.runtime_capabilities import CapabilityFamily


class PadletCollaborationAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="padlet",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Prep-only Padlet collaboration adapter skeleton.",
    )

    def link(self, request: CollaborationLinkRequest) -> CollaborationLinkResult:
        raise RuntimeError(
            "PadletCollaborationAdapter is prep-only and not runtime-active."
        )
