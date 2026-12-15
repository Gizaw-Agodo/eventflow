from uuid import UUID

from app.core.exceptions import NotFoundException, ForbiddenException
from app.modules.authorization.schemas import OrganizationAccess
from app.modules.memberships.repository import MembershipRepository
from app.modules.organizations.repository import OrganizationRepository
from app.modules.users.models import User


class AuthorizationService:
    def __init__(
        self,
        organization_repository: OrganizationRepository,
        membership_repository: MembershipRepository,
    ):
        self.organization_repository = organization_repository
        self.membership_repository = membership_repository

    async def require_organization_member(
        self,
        organization_id: UUID,
        user: User,
    ) -> OrganizationAccess:
        organization = await self.organization_repository.get_by_id(organization_id)

        if not organization:
            raise NotFoundException("Organization not found")

        membership = await self.membership_repository.get(
            organization_id=organization_id,
            user_id=user.id,
        )

        if not membership:
            raise NotFoundException("Organization not found")

        return OrganizationAccess(
            user=user,
            membership=membership,
        )

    async def require_organization_roles(
        self,
        organization_id: UUID,
        user: User,
        allowed_roles: set[str],
    ) -> OrganizationAccess:
        access = await self.require_organization_member(
            organization_id=organization_id,
            user=user,
        )

        if access.role not in allowed_roles:
            raise ForbiddenException(
                "You do not have permission to perform this action"
            )

        return access
