from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.integration_adapters import (
    DeliveryBindingRequest,
    DeliveryBindingResult,
)
from app.contracts.runtime_capabilities import CapabilityFamily


class LtiDeliveryAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="lti",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Prep-only LTI 1.3 delivery adapter skeleton.",
    )

    def bind_delivery(self, request: DeliveryBindingRequest) -> DeliveryBindingResult:
        raise RuntimeError("LtiDeliveryAdapter is prep-only and not runtime-active.")
