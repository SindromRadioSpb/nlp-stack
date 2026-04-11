from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infra.db.models.content_models import (
    ContentPackage,
    DocumentSegment,
    SourceDocument,
    TextUnit,
)


class ContentPackageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def _get_loaded(self, package_id: str) -> ContentPackage | None:
        for value in self.session.identity_map.values():
            if isinstance(value, ContentPackage) and value.package_id == package_id:
                return value
        return None

    async def get_by_id(self, package_id: str) -> ContentPackage | None:
        stmt = select(ContentPackage).where(ContentPackage.package_id == package_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get(self, package_id: str) -> ContentPackage | None:
        return await self.get_by_id(package_id)

    async def get_all_for_org(
        self, organization_id: str, limit: int = 100, offset: int = 0
    ) -> list[ContentPackage]:
        stmt = (
            select(ContentPackage)
            .join(
                SourceDocument,
                ContentPackage.source_document_id == SourceDocument.document_id,
            )
            .where(SourceDocument.organization_id == organization_id)
            .order_by(ContentPackage.package_id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_all_by_status(
        self,
        status: str,
        review_state: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ContentPackage]:
        stmt = select(ContentPackage).where(ContentPackage.status == status)
        if review_state is not None:
            stmt = stmt.where(ContentPackage.review_state == review_state)
        stmt = (
            stmt.order_by(ContentPackage.package_id.desc()).offset(offset).limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_all_for_creator(
        self,
        created_by: str,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ContentPackage]:
        stmt = (
            select(ContentPackage)
            .where(ContentPackage.created_by == created_by)
            .order_by(ContentPackage.package_id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, **kwargs) -> ContentPackage:
        row = ContentPackage(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, package_id: str, **kwargs) -> ContentPackage | None:
        payload = {
            key: value for key, value in kwargs.items() if hasattr(ContentPackage, key)
        }
        if not payload:
            return self._get_loaded(package_id)

        row = self._get_loaded(package_id)
        if row is not None:
            for key, value in payload.items():
                setattr(row, key, value)
            await self.session.flush()
            return row

        stmt = (
            update(ContentPackage)
            .where(ContentPackage.package_id == package_id)
            .values(**payload)
        )
        result = await self.session.execute(stmt)
        if int(result.rowcount or 0) == 0:
            return None
        await self.session.flush()
        return self._get_loaded(package_id)

    async def update_status(
        self, package_id: str, status: str, review_state: str | None = None
    ) -> ContentPackage | None:
        payload: dict[str, object] = {"status": status}
        if review_state is not None:
            payload["review_state"] = review_state
        return await self.update(package_id, **payload)

    async def update_version(
        self, package_id: str, version_id: str
    ) -> ContentPackage | None:
        return await self.update(package_id, current_version_id=version_id)

    async def delete(self, package_id: str) -> bool:
        row = self._get_loaded(package_id)
        if row is not None:
            await self.session.delete(row)
            await self.session.flush()
            return True

        stmt = delete(ContentPackage).where(ContentPackage.package_id == package_id)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return int(result.rowcount or 0) > 0


class TextUnitRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_package(self, package_id: str) -> list[TextUnit]:
        stmt = (
            select(TextUnit)
            .where(TextUnit.package_id == package_id)
            .order_by(TextUnit.unit_order.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def list_for_package(self, package_id: str) -> list[TextUnit]:
        return await self.get_for_package(package_id)

    async def get_by_id(self, text_unit_id: str) -> TextUnit | None:
        stmt = select(TextUnit).where(TextUnit.text_unit_id == text_unit_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def upsert(self, **kwargs) -> TextUnit:
        package_id = kwargs["package_id"]
        unit_order = kwargs["unit_order"]
        stmt = select(TextUnit).where(
            TextUnit.package_id == package_id, TextUnit.unit_order == unit_order
        )
        result = await self.session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            row = TextUnit(**kwargs)
            self.session.add(row)
        else:
            for key, value in kwargs.items():
                if hasattr(row, key):
                    setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete_for_package(self, package_id: str) -> int:
        stmt = delete(TextUnit).where(TextUnit.package_id == package_id)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return int(result.rowcount or 0)


class SourceDocumentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, document_id: str) -> SourceDocument | None:
        stmt = (
            select(SourceDocument)
            .options(selectinload(SourceDocument.segments))
            .where(SourceDocument.document_id == document_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_checksum(self, checksum: str) -> SourceDocument | None:
        stmt = select(SourceDocument).where(SourceDocument.checksum_sha256 == checksum)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all_for_org(
        self, organization_id: str, limit: int = 100, offset: int = 0
    ) -> list[SourceDocument]:
        stmt = (
            select(SourceDocument)
            .where(SourceDocument.organization_id == organization_id)
            .order_by(SourceDocument.document_id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_all_for_creator(
        self,
        created_by: str,
        limit: int = 100,
        offset: int = 0,
    ) -> list[SourceDocument]:
        stmt = (
            select(SourceDocument)
            .where(SourceDocument.created_by == created_by)
            .order_by(SourceDocument.document_id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, **kwargs) -> SourceDocument:
        row = SourceDocument(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, document_id: str, **kwargs) -> SourceDocument | None:
        row = await self.get_by_id(document_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def update_status(
        self,
        document_id: str,
        status: str,
        parse_confidence: float | None = None,
    ) -> SourceDocument | None:
        payload: dict[str, object] = {"ingestion_status": status}
        if parse_confidence is not None:
            payload["parse_confidence"] = parse_confidence
        return await self.update(document_id, **payload)

    async def delete(self, document_id: str) -> bool:
        row = await self.get_by_id(document_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class DocumentSegmentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_document(self, document_id: str) -> list[DocumentSegment]:
        stmt = (
            select(DocumentSegment)
            .where(DocumentSegment.document_id == document_id)
            .order_by(DocumentSegment.order_index.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, segment_id: str) -> DocumentSegment | None:
        stmt = select(DocumentSegment).where(DocumentSegment.segment_id == segment_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, **kwargs) -> DocumentSegment:
        row = DocumentSegment(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def bulk_create(self, segments: Sequence[dict]) -> int:
        if not segments:
            return 0
        rows = [DocumentSegment(**segment) for segment in segments]
        self.session.add_all(rows)
        await self.session.flush()
        return len(rows)

    async def delete_for_document(self, document_id: str) -> int:
        stmt = delete(DocumentSegment).where(DocumentSegment.document_id == document_id)
        result = await self.session.execute(stmt)
        await self.session.flush()
        return int(result.rowcount or 0)


ContentPackageRepositoryImpl = ContentPackageRepository
TextUnitRepositoryImpl = TextUnitRepository
SourceDocumentRepositoryImpl = SourceDocumentRepository
DocumentSegmentRepositoryImpl = DocumentSegmentRepository
