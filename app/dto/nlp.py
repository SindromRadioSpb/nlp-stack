from __future__ import annotations

from app.dto.common import DTOModel


class LemmaDTO(DTOModel):
    lemma_id: str
    lemma_text: str
    root_text: str | None = None
    pos: str | None = None
    default_gloss_ru: str | None = None


class TokenDTO(DTOModel):
    token_id: str
    text_unit_id: str
    order_index: int
    token_text: str
    norm_text: str
    is_ambiguous: bool


class WordFormAnalysisDTO(DTOModel):
    analysis_id: str
    token_id: str
    lemma_id: str | None = None
    binyan: str | None = None
    tense: str | None = None
    person: str | None = None
    gender: str | None = None
    number_value: str | None = None
    prefixes: list = []
    suffixes: list = []
    confidence: float | None = None
    ambiguity_rank: int


class DiacritizedFormDTO(DTOModel):
    diacritized_form_id: str
    token_id: str
    form_with_niqqud: str
    stress_pattern: str | None = None
    pronunciation_key: str | None = None
    confidence: float | None = None


class AmbiguityFlagDTO(DTOModel):
    ambiguity_flag_id: str
    token_id: str
    flag_type: str
    severity: str
    details_json: dict


class HebrewAnalysisResultDTO(DTOModel):
    text_unit_id: str
    tokens: list[TokenDTO]
    analyses: list[WordFormAnalysisDTO]
    lemmas: list[LemmaDTO]
    diacritized_forms: list[DiacritizedFormDTO]
    ambiguity_flags: list[AmbiguityFlagDTO]
