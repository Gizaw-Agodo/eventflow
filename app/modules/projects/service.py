from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    ConflictException,
    NotFoundException,
)
from app.modules.organizations.models import Organization
from app.modules.organizations.repository import OrganizationRepository
from app.modules.memberships.repository import MembershipRepository
from app.modules.projects.models import Environment, Project
from app.modules.projects.repository import ProjectRepository
from app.modules.projects.schemas import (
    EnvironmentName,
    ProjectCreate,
    ProjectUpdate,
)
from app.modules.users.models import User


class ProjectService:

    def __init__(
        self,
        db: AsyncSession,
        repository: ProjectRepository,
        organization_repository: OrganizationRepository,
        membership_repository: MembershipRepository,
        current_user: User,
    ):
        self.db = db
        self.repository = repository
        self.organization_repository = organization_repository
        self.membership_repository = membership_repository
        self.current_user = current_user

    async def _get_organization(self, organization_id: UUID) -> Organization:
        organization = await self.organization_repository.get_by_id(organization_id)

        if not organization:
            raise NotFoundException("Organization not found")

        membership = await self.membership_repository.get(
            organization_id=organization_id,
            user_id=self.current_user.id,
        )

        if not membership:
            raise NotFoundException("Organization not found")

        return organization

    async def _get_project(
        self,
        organization_id: UUID,
        project_id: UUID,
    ) -> Project:
        await self._get_organization(organization_id)

        project = await self.repository.get_by_id(project_id)

        if not project or project.organization_id != organization_id:
            raise NotFoundException("Project not found")

        return project

    async def create(
        self,
        organization_id: UUID,
        data: ProjectCreate,
    ) -> Project:
        await self._get_organization(organization_id)

        existing_project = await self.repository.get_by_slug(
            organization_id=organization_id,
            slug=data.slug,
        )

        if existing_project:
            raise ConflictException("Project slug already exists")

        project = Project(
            organization_id=organization_id,
            name=data.name,
            slug=data.slug,
        )

        try:
            project = await self.repository.create(project)

            for environment_name in EnvironmentName:
                await self.repository.create_environment(
                    Environment(
                        project_id=project.id,
                        name=environment_name.value,
                    )
                )

            await self.db.commit()
            await self.db.refresh(project)

            return project

        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictException("Project or environment already exists") from exc

        except Exception:
            await self.db.rollback()
            raise

    async def get_by_id(
        self,
        organization_id: UUID,
        project_id: UUID,
    ) -> Project:
        return await self._get_project(
            organization_id=organization_id,
            project_id=project_id,
        )

    async def get_all(
        self,
        organization_id: UUID,
    ) -> list[Project]:
        await self._get_organization(organization_id)

        return await self.repository.get_by_organization(
            organization_id=organization_id
        )

    async def update(
        self,
        organization_id: UUID,
        project_id: UUID,
        data: ProjectUpdate,
    ) -> Project:
        project = await self._get_project(
            organization_id=organization_id,
            project_id=project_id,
        )

        update_data = data.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )

        if not update_data:
            return project

        if "slug" in update_data:
            existing_project = await self.repository.get_by_slug(
                organization_id=organization_id,
                slug=update_data["slug"],
            )

            if existing_project and existing_project.id != project.id:
                raise ConflictException("Project slug already exists")

        for field, value in update_data.items():
            setattr(project, field, value)

        try:
            result = await self.repository.update(project)
            await self.db.commit()
            await self.db.refresh(result)

            return result

        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictException(
                "Project update conflicts with existing data"
            ) from exc

        except Exception:
            await self.db.rollback()
            raise

    async def delete(
        self,
        organization_id: UUID,
        project_id: UUID,
    ) -> None:
        project = await self._get_project(
            organization_id=organization_id,
            project_id=project_id,
        )
        
        try:
            await self.repository.delete(project)
            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise

    async def get_environments(
        self,
        organization_id: UUID,
        project_id: UUID,
    ) -> list[Environment]:
        await self._get_project(
            organization_id=organization_id,
            project_id=project_id,
        )

        return await self.repository.get_environments(project_id)
