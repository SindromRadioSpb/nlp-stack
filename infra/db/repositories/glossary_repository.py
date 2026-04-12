from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from infra.db.models.content_models import ContentPackage
from infra.db.models.course_models import Lesson, Module
from infra.db.models.glossary_models import (
    GlossaryEntry,
    GlossaryScope,
    PhraseBankEntry,
    TermCandidate,
)


class GlossaryEntryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[GlossaryEntry]:
        stmt = (
            select(GlossaryEntry)
            .order_by(GlossaryEntry.glossary_entry_id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, entry_id: str) -> GlossaryEntry | None:
        stmt = select(GlossaryEntry).where(GlossaryEntry.glossary_entry_id == entry_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_term(
        self, scope_id: str, normalized_he: str
    ) -> GlossaryEntry | None:
        stmt = select(GlossaryEntry).where(
            GlossaryEntry.scope_id == scope_id,
            GlossaryEntry.normalized_term_he == normalized_he,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all_for_scope(
        self,
        scope_id: str,
        status: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[GlossaryEntry]:
        stmt = select(GlossaryEntry).where(GlossaryEntry.scope_id == scope_id)
        if status is not None:
            stmt = stmt.where(GlossaryEntry.status == status)
        stmt = (
            stmt.order_by(GlossaryEntry.glossary_entry_id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_approved_for_scope(self, scope_id: str) -> list[GlossaryEntry]:
        return await self.get_all_for_scope(
            scope_id=scope_id, status="approved", limit=10000, offset=0
        )

    async def create(self, **kwargs) -> GlossaryEntry:
        row = GlossaryEntry(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def approve(self, entry_id: str, **kwargs) -> GlossaryEntry | None:
        row = await self.get_by_id(entry_id)
        if row is None:
            return None
        row.status = "approved"
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, entry_id: str) -> bool:
        row = await self.get_by_id(entry_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True

    async def search_in_scope(
        self, query: str, scope_ids: Sequence[str], limit: int = 50
    ) -> list[GlossaryEntry]:
        if not scope_ids:
            return []
        like_q = f"%{query.lower()}%"
        stmt = (
            select(GlossaryEntry)
            .where(
                GlossaryEntry.scope_id.in_(scope_ids),
                or_(
                    GlossaryEntry.normalized_term_he.ilike(like_q),
                    GlossaryEntry.source_term_he.ilike(like_q),
                    GlossaryEntry.target_term_ru.ilike(like_q),
                ),
            )
            .order_by(GlossaryEntry.glossary_entry_id.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def resolve_entries(self, scope_ids: Sequence[str]) -> list[GlossaryEntry]:
        if not scope_ids:
            return []
        stmt = select(GlossaryEntry).where(
            GlossaryEntry.scope_id.in_(scope_ids), GlossaryEntry.status == "approved"
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def resolve_entries_for_package(self, package_id: str) -> list[GlossaryEntry]:
        scope_repo = GlossaryScopeRepository(self.session)
        scope_ids = await scope_repo.resolve_scope_ids_for_package(package_id)
        return await self.resolve_entries(scope_ids)


class GlossaryScopeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, scope_id: str) -> GlossaryScope | None:
        stmt = select(GlossaryScope).where(GlossaryScope.scope_id == scope_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_for_owner(
        self, owner_ref_id: str, scope_type: str | None = None
    ) -> list[GlossaryScope]:
        stmt = select(GlossaryScope).where(GlossaryScope.owner_ref_id == owner_ref_id)
        if scope_type is not None:
            stmt = stmt.where(GlossaryScope.scope_type == scope_type)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, **kwargs) -> GlossaryScope:
        row = GlossaryScope(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def resolve_scope_ids_for_package(self, package_id_or_package) -> list[str]:
        if isinstance(package_id_or_package, str):
            pkg_stmt = (
                select(ContentPackage)
                .options(joinedload(ContentPackage.lesson).joinedload(Lesson.module))
                .where(ContentPackage.package_id == package_id_or_package)
            )
            package = (await self.session.execute(pkg_stmt)).scalar_one_or_none()
        else:
            package = package_id_or_package
        if package is None:
            return []

        owner_ids: list[str] = []
        lesson_id = package.lesson_id
        course_id: str | None = None
        org_id: str | None = None
        if lesson_id:
            lesson_stmt = select(Lesson).where(Lesson.lesson_id == lesson_id)
            lesson = (await self.session.execute(lesson_stmt)).scalar_one_or_none()
            if lesson is not None:
                owner_ids.append(lesson.lesson_id)
                module_stmt = select(Module).where(Module.module_id == lesson.module_id)
                module = (await self.session.execute(module_stmt)).scalar_one_or_none()
                if module is not None:
                    course_id = module.course_id
        if course_id:
            owner_ids.append(course_id)
        if package.source_document_id:
            doc_stmt = select(ContentPackage).where(
                ContentPackage.package_id == package.package_id
            )
            pkg = (await self.session.execute(doc_stmt)).scalar_one_or_none()
            if pkg is not None and pkg.source_document_id:
                from infra.db.models.content_models import SourceDocument

                sd_stmt = select(SourceDocument).where(
                    SourceDocument.document_id == pkg.source_document_id
                )
                sd = (await self.session.execute(sd_stmt)).scalar_one_or_none()
                if sd is not None:
                    org_id = sd.organization_id
        if org_id:
            owner_ids.append(org_id)
        owner_ids.append("global")

        stmt = select(GlossaryScope).where(GlossaryScope.owner_ref_id.in_(owner_ids))
        rows = list((await self.session.execute(stmt)).scalars().all())
        by_owner = {row.owner_ref_id: row.scope_id for row in rows}

        ordered: list[str] = []
        if lesson_id and lesson_id in by_owner:
            ordered.append(by_owner[lesson_id])
        if course_id and course_id in by_owner:
            ordered.append(by_owner[course_id])
        if org_id and org_id in by_owner:
            ordered.append(by_owner[org_id])
        if "global" in by_owner:
            ordered.append(by_owner["global"])
        return ordered


class PhraseBankRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_scope(self, scope_id: str) -> list[PhraseBankEntry]:
        stmt = select(PhraseBankEntry).where(PhraseBankEntry.scope_id == scope_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, phrase_id: str) -> PhraseBankEntry | None:
        stmt = select(PhraseBankEntry).where(PhraseBankEntry.phrase_id == phrase_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, **kwargs) -> PhraseBankEntry:
        row = PhraseBankEntry(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def delete(self, phrase_id: str) -> bool:
        row = await self.get_by_id(phrase_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True

    async def resolve_entries(self, scope_ids: Sequence[str]) -> list[PhraseBankEntry]:
        if not scope_ids:
            return []
        stmt = select(PhraseBankEntry).where(PhraseBankEntry.scope_id.in_(scope_ids))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class TermCandidateRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_package(
        self,
        package_id: str,
        status: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[TermCandidate]:
        stmt = select(TermCandidate).where(TermCandidate.package_id == package_id)
        if status is not None:
            stmt = stmt.where(TermCandidate.candidate_status == status)
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, candidate_id: str) -> TermCandidate | None:
        stmt = select(TermCandidate).where(
            TermCandidate.term_candidate_id == candidate_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def upsert(self, **kwargs) -> TermCandidate:
        pkg_id = kwargs["package_id"]
        term = kwargs["normalized_term_he"]
        stmt = select(TermCandidate).where(
            and_(
                TermCandidate.package_id == pkg_id,
                TermCandidate.normalized_term_he == term,
            )
        )
        row = (await self.session.execute(stmt)).scalar_one_or_none()
        if row is None:
            row = TermCandidate(**kwargs)
            self.session.add(row)
        else:
            for key, value in kwargs.items():
                if hasattr(row, key):
                    setattr(row, key, value)
        await self.session.flush()
        return row

    async def bulk_upsert(self, candidates: Sequence[dict]) -> int:
        changed = 0
        for item in candidates:
            await self.upsert(**item)
            changed += 1
        return changed


GlossaryEntryRepositoryImpl = GlossaryEntryRepository
GlossaryScopeRepositoryImpl = GlossaryScopeRepository
PhraseBankRepositoryImpl = PhraseBankRepository
TermCandidateRepositoryImpl = TermCandidateRepository
