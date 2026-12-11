from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.organizations.models import Organization
from app.modules.memberships.models import OrganizationMember


class OrganizationRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, organization: Organization) -> Organization:
        self.db.add(organization)
        await self.db.flush()
        await self.db.refresh(organization)
        return organization

    async def get_by_id(self, organization_id: UUID) -> Organization | None:
        result = await self.db.execute(
            select(Organization).where(Organization.id == organization_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(
        self,
        user_id: UUID,
    ) -> list[Organization]:
        result = await self.db.execute(
            select(Organization)
            .join(
                OrganizationMember,
                OrganizationMember.organization_id == Organization.id,
            )
            .where(OrganizationMember.user_id == user_id)
            .order_by(Organization.created_at.desc())
        )

        return list(result.scalars().all())

    async def get_by_slug(self, slug: str) -> Organization | None:
        result = await self.db.execute(
            select(Organization).where(Organization.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Organization]:
        result = await self.db.execute(
            select(Organization).order_by(Organization.created_at.desc())
        )
        return list(result.scalars().all())

    async def delete(self, organization: Organization) -> None:
        await self.db.delete(organization)
