from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.authorization.service import AuthorizationService
from app.modules.memberships.repository import MembershipRepository
from app.modules.organizations.repository import OrganizationRepository
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.modules.authorization.schemas import OrganizationAccess
from app.modules.authorization.service import AuthorizationService
from app.modules.memberships.repository import MembershipRepository
from app.modules.organizations.repository import OrganizationRepository
from app.modules.users.models import User


def get_authorization_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AuthorizationService:
    return AuthorizationService(
        organization_repository=OrganizationRepository(db),
        membership_repository=MembershipRepository(db),
    )

def require_organization_roles(*roles: str):
    async def dependency(
        organization_id: UUID,
        user: Annotated[User, Depends(get_current_user)],
        authorization: Annotated[
            AuthorizationService,
            Depends(get_authorization_service),
        ],
    ) -> OrganizationAccess:
        return await authorization.require_organization_roles(
            organization_id=organization_id,
            user=user,
            allowed_roles=set(roles),
        )

    return dependency