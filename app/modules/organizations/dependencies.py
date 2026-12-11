
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.modules.memberships.repository import MembershipRepository
from app.modules.organizations.repository import OrganizationRepository
from app.modules.organizations.service import OrganizationService
from app.modules.users.repository import UserRepository


def get_organization_service(
    db: AsyncSession = Depends(get_db),
) -> OrganizationService:
    organization_repository = OrganizationRepository(db)
    user_repository = UserRepository(db)
    membership_repository = MembershipRepository(db)

    return OrganizationService(
        db=db,
        repository=organization_repository,
        user_repository=user_repository,
        membership_repository=membership_repository,
        current_user= Depends(get_current_user)
    )
