from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.authorization.service import AuthorizationService
from app.modules.memberships.repository import MembershipRepository
from app.modules.organizations.repository import OrganizationRepository


def get_authorization_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AuthorizationService:
    return AuthorizationService(
        organization_repository=OrganizationRepository(db),
        membership_repository=MembershipRepository(db),
    )