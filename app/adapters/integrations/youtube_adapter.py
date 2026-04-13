from __future__ import annotations

from app.adapters.registry import AdapterDescriptor
from app.contracts.integration_adapters import VideoAssetDescriptor, VideoAssetRequest
from app.contracts.runtime_capabilities import CapabilityFamily


class YouTubeVideoAssetAdapter:
    descriptor = AdapterDescriptor(
        adapter_id="youtube",
        family=CapabilityFamily.INTEGRATIONS,
        maturity="pilot blueprint",
        optional_dependency_group="integrations",
        notes="Prep-only YouTube structured asset adapter skeleton.",
    )

    def describe_asset(self, request: VideoAssetRequest) -> VideoAssetDescriptor:
        raise RuntimeError(
            "YouTubeVideoAssetAdapter is prep-only and not runtime-active."
        )
