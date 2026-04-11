from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infra.db.models.nlp_models import Lemma, Token


class LemmaRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, lemma_id: str) -> Lemma | None:
        stmt = select(Lemma).where(Lemma.lemma_id == lemma_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[Lemma]:
        stmt = select(Lemma).offset(offset).limit(limit)
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> Lemma:
        row = Lemma(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, lemma_id: str, **kwargs) -> Lemma | None:
        row = await self.get_by_id(lemma_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, lemma_id: str) -> bool:
        row = await self.get_by_id(lemma_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class TokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, token_id: str) -> Token | None:
        stmt = select(Token).where(Token.token_id == token_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[Token]:
        stmt = select(Token).offset(offset).limit(limit)
        return list((await self.session.execute(stmt)).scalars().all())

    async def get_for_text_unit(self, text_unit_id: str) -> list[Token]:
        stmt = (
            select(Token)
            .where(Token.text_unit_id == text_unit_id)
            .order_by(Token.order_index.asc())
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, **kwargs) -> Token:
        row = Token(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, token_id: str, **kwargs) -> Token | None:
        row = await self.get_by_id(token_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, token_id: str) -> bool:
        row = await self.get_by_id(token_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True
