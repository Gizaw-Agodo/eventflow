from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException, ForbiddenException
from app.modules.organizations.models import Organization
from app.modules.organizations.repository import OrganizationRepository
from app.modules.organizations.schemas import OrganizationUpdate, OrganizationCreate
from app.modules.memberships.repository import MembershipRepository
from app.modules.users.repository import UserRepository
from app.modules.memberships.models import OrganizationMember
from app.modules.users.models import User


class OrganizationService:

    def __init__(
        self,
        db: AsyncSession,
        repository: OrganizationRepository,
        user_repository: UserRepository,
        membership_repository: MembershipRepository,
        current_user: User,
    ):
        self.db = db
        self.repository = repository
        self.user_repository = user_repository
        self.membership_repository = membership_repository
        self.current_user = current_user

    async def _get_membership(
        self,
        organization_id: UUID,
    ) -> OrganizationMember:
        membership = await self.membership_repository.get(
            organization_id=organization_id,
            user_id=self.current_user.id,
        )

        if not membership:
            raise NotFoundException("Organization not found")

        return membership

    async def _get_organization(
        self,
        organization_id: UUID,
    ) -> Organization:
        organization = await self.repository.get_by_id(organization_id)

        if not organization:
            raise NotFoundException("Organization not found")

        return organization

    async def _require_roles(
        self,
        organization_id: UUID,
        allowed_roles: set[str],
    ) -> OrganizationMember:
        membership = await self._get_membership(organization_id)

        if membership.role not in allowed_roles:
            raise ForbiddenException(
                "You do not have permission to perform this action"
            )

        return membership

    async def create(
        self,
        data: OrganizationCreate,
        owner_id: UUID,
    ) -> Organization:
        owner = await self.user_repository.get_by_id(owner_id)

        if not owner:
            raise NotFoundException("User not found")

        existing = await self.repository.get_by_slug(data.slug)

        if existing:
            raise ConflictException("Organization slug already exists")

        organization = Organization(
            name=data.name,
            slug=data.slug,
        )

        try:
            organization = await self.repository.create(organization)

            membership = OrganizationMember(
                organization_id=organization.id,
                user_id=owner.id,
                role="owner",
            )

            await self.membership_repository.create(membership)

            await self.db.commit()
            return organization

        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictException(
                "Organization slug or membership already exists"
            ) from exc

        except Exception:
            await self.db.rollback()
            raise

    async def get_by_id(self, organization_id: UUID) -> Organization:
        organization = await self.repository.get_by_id(organization_id)

        if not organization:
            raise NotFoundException("Organization not found")

        return organization

    async def get_by_slug(self, slug: str) -> Organization:
        organization = await self.repository.get_by_slug(slug)

        if not organization:
            raise NotFoundException("Organization not found")

        return organization

    async def get_all(self) -> list[Organization]:
        return await self.repository.get_all()

    async def update(
        self,
        organization_id: UUID,
        data: OrganizationUpdate,
    ) -> Organization:

        await self._require_roles(organization_id, {"owner", "admin"})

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
        await self._require_roles(organization_id, {"owner"})
        organization = await self.get_by_id(organization_id)

        try:
            await self.repository.delete(organization)
            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise
