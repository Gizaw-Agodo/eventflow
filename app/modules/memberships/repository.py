from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.memberships.models import OrganizationMember


class MembershipRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        membership: OrganizationMember,
    ) -> OrganizationMember:
        self.db.add(membership)
        await self.db.flush()
        await self.db.refresh(membership)

        return membership

    async def get(
        self,
        organization_id: UUID,
        user_id: UUID,
    ) -> OrganizationMember | None:
        result = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == organization_id,
                OrganizationMember.user_id == user_id,
            )
        )

        return result.scalar_one_or_none()

    async def get_by_organization(
        self,
        organization_id: UUID,
    ) -> list[OrganizationMember]:
        result = await self.db.execute(
            select(OrganizationMember)
            .where(OrganizationMember.organization_id == organization_id)
            .order_by(OrganizationMember.joined_at.desc())
        )

        return list(result.scalars().all())

    async def get_by_user_and_organization(
        self,
        user_id: UUID,
        organization_id: UUID,
    ) -> OrganizationMember | None:
        result = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.user_id == user_id,
                OrganizationMember.organization_id == organization_id,
            )
        )

        return result.scalar_one_or_none()

    async def delete(
        self,
        membership: OrganizationMember,
    ) -> None:
        await self.db.delete(membership)
