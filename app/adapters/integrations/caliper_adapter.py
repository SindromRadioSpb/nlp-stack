from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.integration_adapters import (
    TelemetryExportRequest,
    TelemetryExportResult,
)
from app.contracts.runtime_capabilities import CapabilityFamily


class CaliperTelemetryAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="caliper",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Prep-only Caliper telemetry adapter skeleton.",
    )

    def export(self, request: TelemetryExportRequest) -> TelemetryExportResult:
        raise RuntimeError(
            "CaliperTelemetryAdapter is prep-only and not runtime-active."
        )
