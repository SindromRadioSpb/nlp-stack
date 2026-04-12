from __future__ import annotations

from pydantic import Field

from app.dto.common import DTOModel


class SearchResultDTO(DTOModel):
    object_type: str
    object_id: str
    title: str
    subtitle: str
    status: str
    deep_link: str
    context_label: str
    ranking_score: int
    ranking_explanation: list[str] = Field(default_factory=list)
    matched_fields: list[str] = Field(default_factory=list)
    visibility_state: str = "available"


class SearchResponseDTO(DTOModel):
    trace_id: str
    query: str
    actor_id: str
    results: list[SearchResultDTO] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class SearchContextLinkDTO(DTOModel):
    label: str
    object_type: str
    object_id: str
    deep_link: str


class SearchContextPanelDTO(DTOModel):
    trace_id: str
    object_type: str
    object_id: str
    title: str
    subtitle: str
    state_summary: str
    neighboring_links: list[SearchContextLinkDTO] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
