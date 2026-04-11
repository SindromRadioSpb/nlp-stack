from __future__ import annotations

from app.dto.common import DTOModel


class GlossaryScopeDTO(DTOModel):
    scope_id: str
    scope_type: str
    owner_ref_id: str
    created_by: str


class GlossaryEntryDTO(DTOModel):
    glossary_entry_id: str
    scope_id: str
    source_term_he: str
    normalized_term_he: str
    target_term_ru: str
    explanation_ru: str | None = None
    domain_tag: str | None = None
    status: str
    provenance: str | None = None
    owner_user_id: str


class TermCandidateDTO(DTOModel):
    term_candidate_id: str
    package_id: str
    source_term_he: str
    normalized_term_he: str
    candidate_translation_ru: str | None = None
    confidence: float | None = None
    candidate_status: str


class ResolvedGlossaryDTO(DTOModel):
    scope_ids: list[str]
    entries: list[GlossaryEntryDTO]
    phrase_entries: list[dict]
