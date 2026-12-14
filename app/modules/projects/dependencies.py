from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.modules.memberships.repository import MembershipRepository
from app.modules.organizations.repository import OrganizationRepository
from app.modules.projects.repository import ProjectRepository
from app.modules.projects.service import ProjectService
from app.modules.users.models import User


def get_project_service(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProjectService:
    project_repository = ProjectRepository(db)
    organization_repository = OrganizationRepository(db)
    membership_repository = MembershipRepository(db)

    return ProjectService(
        db=db,
        repository=project_repository,
        organization_repository=organization_repository,
        membership_repository=membership_repository,
        current_user=current_user,
    )