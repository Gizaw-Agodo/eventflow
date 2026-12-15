from uuid import UUID

from app.core.exceptions import NotFoundException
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
        organization = await self.organization_repository.get_by_id(
            organization_id
        )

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