from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class DTOModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ActorDTO(DTOModel):
    user_id: str
    display_name: str | None = None
    role_codes: list[str] = []


class PaginationDTO(DTOModel):
    skip: int = 0
    limit: int = 50
    total: int | None = None
