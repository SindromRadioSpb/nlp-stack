from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.integration_adapters import (
    TelemetryExportRequest,
    TelemetryExportResult,
)
from app.contracts.runtime_capabilities import CapabilityFamily


class XApiTelemetryAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="xapi",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Prep-only xAPI telemetry adapter skeleton.",
    )

    def export(self, request: TelemetryExportRequest) -> TelemetryExportResult:
        raise RuntimeError("XApiTelemetryAdapter is prep-only and not runtime-active.")
