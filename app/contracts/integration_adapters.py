from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class VideoAssetRequest:
    source_url: str
    package_id: str | None = None


@dataclass(frozen=True)
class VideoAssetDescriptor:
    source_url: str
    provider_name: str
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class DeliveryBindingRequest:
    package_id: str
    destination_id: str
    cohort_id: str | None = None


@dataclass(frozen=True)
class DeliveryBindingResult:
    provider_name: str
    external_ref: str | None = None
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class TelemetryExportRequest:
    package_id: str
    event_count: int


@dataclass(frozen=True)
class TelemetryExportResult:
    provider_name: str
    exported: bool
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class CollaborationLinkRequest:
    package_id: str
    external_url: str


@dataclass(frozen=True)
class CollaborationLinkResult:
    provider_name: str
    link_ref: str | None = None
    warnings: tuple[str, ...] = field(default_factory=tuple)


class VideoAssetAdapter(Protocol):
    def describe_asset(self, request: VideoAssetRequest) -> VideoAssetDescriptor: ...


class DeliveryAdapter(Protocol):
    def bind_delivery(
        self, request: DeliveryBindingRequest
    ) -> DeliveryBindingResult: ...


class TelemetryAdapter(Protocol):
    def export(self, request: TelemetryExportRequest) -> TelemetryExportResult: ...


class CollaborationAdapter(Protocol):
    def link(self, request: CollaborationLinkRequest) -> CollaborationLinkResult: ...
