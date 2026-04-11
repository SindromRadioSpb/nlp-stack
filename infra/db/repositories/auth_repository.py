from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infra.db.models.auth_models import Organization, Role, UserAccount, UserRole


class OrganizationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, organization_id: str) -> Organization | None:
        return await self.session.get(Organization, organization_id)

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[Organization]:
        result = await self.session.execute(
            select(Organization).offset(offset).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> Organization:
        row = Organization(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, organization_id: str, **kwargs) -> Organization | None:
        row = await self.get_by_id(organization_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, organization_id: str) -> bool:
        row = await self.get_by_id(organization_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: str) -> UserAccount | None:
        return await self.session.get(UserAccount, user_id)

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[UserAccount]:
        result = await self.session.execute(
            select(UserAccount).offset(offset).limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_email(self, email: str) -> UserAccount | None:
        result = await self.session.execute(
            select(UserAccount).where(UserAccount.email == email)
        )
        return result.scalar_one_or_none()

    async def create(self, **kwargs) -> UserAccount:
        row = UserAccount(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, user_id: str, **kwargs) -> UserAccount | None:
        row = await self.get_by_id(user_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, user_id: str) -> bool:
        row = await self.get_by_id(user_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class RoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, role_id: str) -> Role | None:
        return await self.session.get(Role, role_id)

    async def get_by_code(self, code: str) -> Role | None:
        result = await self.session.execute(select(Role).where(Role.code == code))
        return result.scalar_one_or_none()

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[Role]:
        result = await self.session.execute(select(Role).offset(offset).limit(limit))
        return list(result.scalars().all())

    async def create(self, **kwargs) -> Role:
        row = Role(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, role_id: str, **kwargs) -> Role | None:
        row = await self.get_by_id(role_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, role_id: str) -> bool:
        row = await self.get_by_id(role_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True


class UserRoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_role_id: str) -> UserRole | None:
        return await self.session.get(UserRole, user_role_id)

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[UserRole]:
        result = await self.session.execute(
            select(UserRole).offset(offset).limit(limit)
        )
        return list(result.scalars().all())

    async def get_for_user(self, user_id: str) -> list[UserRole]:
        result = await self.session.execute(
            select(UserRole).where(UserRole.user_id == user_id)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> UserRole:
        row = UserRole(**kwargs)
        self.session.add(row)
        await self.session.flush()
        return row

    async def update(self, user_role_id: str, **kwargs) -> UserRole | None:
        row = await self.get_by_id(user_role_id)
        if row is None:
            return None
        for key, value in kwargs.items():
            if hasattr(row, key):
                setattr(row, key, value)
        await self.session.flush()
        return row

    async def delete(self, user_role_id: str) -> bool:
        row = await self.get_by_id(user_role_id)
        if row is None:
            return False
        await self.session.delete(row)
        await self.session.flush()
        return True
