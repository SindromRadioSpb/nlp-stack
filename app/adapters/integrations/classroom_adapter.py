from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.integration_adapters import (
    DeliveryBindingRequest,
    DeliveryBindingResult,
)
from app.contracts.runtime_capabilities import CapabilityFamily


class GoogleClassroomDeliveryAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="google_classroom",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="later runtime track",
        optional_dependency_group="integrations",
        notes="Prep-only Google Classroom adapter skeleton.",
    )

    def bind_delivery(self, request: DeliveryBindingRequest) -> DeliveryBindingResult:
        raise RuntimeError(
            "GoogleClassroomDeliveryAdapter is prep-only and not runtime-active."
        )
