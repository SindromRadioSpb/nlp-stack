from __future__ import annotations

from app.dto.common import DTOModel


class ReviewBundleDTO(DTOModel):
    review_bundle_id: str
    artifact_type: str
    artifact_id: str
    queue_type: str
    status: str
    severity: str
    assigned_to: str | None = None
    created_by: str


class VersionDTO(DTOModel):
    version_id: str
    artifact_type: str
    artifact_id: str
    parent_version_id: str | None = None
    payload_checksum: str
    diff_summary: str | None = None
    created_by: str


class DiffResultDTO(DTOModel):
    left_version_id: str
    right_version_id: str
    changes: dict[str, dict[str, str | None]]


class ReviewBundleContextDTO(DTOModel):
    bundle: ReviewBundleDTO
    version_lineage: list[str]
    decision_preconditions: dict[str, bool]
    latest_decision: str | None = None
    audit_event_types_recent: list[str]
