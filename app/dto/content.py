from __future__ import annotations

from app.dto.common import DTOModel


class SourceDocumentDTO(DTOModel):
    document_id: str
    organization_id: str | None = None
    source_type: str
    title: str
    language_mix: str
    checksum_sha256: str
    storage_uri: str
    ingestion_status: str
    parse_confidence: float | None = None
    created_by: str


class DocumentSegmentDTO(DTOModel):
    segment_id: str
    document_id: str
    page_no: int | None = None
    order_index: int
    segment_type: str
    raw_text: str | None = None
    normalized_text: str | None = None
    layout_bbox: dict | None = None
    confidence: float | None = None


class TextUnitDTO(DTOModel):
    text_unit_id: str
    package_id: str
    segment_id: str | None = None
    unit_order: int
    source_text_he: str
    adapted_text_he: str | None = None
    aligned_text_ru: str | None = None
    text_level: str | None = None
    readability_score: float | None = None


class ContentPackageDTO(DTOModel):
    package_id: str
    lesson_id: str | None = None
    source_document_id: str | None = None
    package_kind: str
    target_level: str
    domain_tag: str | None = None
    status: str
    review_state: str
    current_version_id: str | None = None
    created_by: str


class PackageAuthoringContextDTO(DTOModel):
    package: ContentPackageDTO
    source_ingestion_state: str | None = None
    glossary_readiness: dict[str, int]
    assignment_publish_prerequisites: dict[str, bool]
