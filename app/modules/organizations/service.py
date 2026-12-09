from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException
from app.modules.organizations.models import Organization
from app.modules.organizations.repository import OrganizationRepository
from app.modules.organizations.schemas import OrganizationCreate
from sqlalchemy.exc import IntegrityError
from app.core.exceptions import ConflictException, NotFoundException
from app.modules.organizations.schemas import OrganizationUpdate
from uuid import UUID


class OrganizationService:

    def __init__(self, db: AsyncSession):
        self.repository = OrganizationRepository(db)
        self.db = db

    async def create(self, data: OrganizationCreate) -> Organization:
        existing = await self.repository.get_by_slug(data.slug)

        if existing:
            raise ConflictException("Organization slug already exists")

        organization = Organization(
            name=data.name,
            slug=data.slug,
        )

        try:
            organization = await self.repository.create(organization)
            await self.db.commit()
            return organization

        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictException("Organization slug already exists") from exc

        except Exception:
            await self.db.rollback()
            raise

    async def get_all(self) -> list[Organization]:
        return await self.repository.get_all()

    async def get_by_id(self, organization_id: UUID) -> Organization:
        organization = await self.repository.get_by_id(organization_id)

        if not organization:
            raise NotFoundException("Organization not found")

        return organization

    async def update(
        self,
        organization_id: UUID,
        data: OrganizationUpdate,
    ) -> Organization:
        organization = await self.get_by_id(organization_id)

        updates = data.model_dump(exclude_unset=True)

        if "slug" in updates and updates["slug"] != organization.slug:
            existing = await self.repository.get_by_slug(updates["slug"])

            if existing:
                raise ConflictException("Organization slug already exists")

        for field, value in updates.items():
            setattr(organization, field, value)

        try:
            await self.db.commit()
            await self.db.refresh(organization)
            return organization

        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictException("Organization slug already exists") from exc

        except Exception:
            await self.db.rollback()
            raise

    async def delete(self, organization_id: UUID) -> None:
        organization = await self.get_by_id(organization_id)

        await self.repository.delete(organization)
        await self.db.commit()
