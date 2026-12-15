from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.projects.models import Environment, Project


class ProjectRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, project: Project) -> Project:
        self.db.add(project)
        await self.db.flush()
        await self.db.refresh(project)
        return project

    async def get_by_id(self, project_id: UUID) -> Project | None:
        result = await self.db.execute(select(Project).where(Project.id == project_id))
        return result.scalar_one_or_none()

    async def get_by_slug(
        self,
        organization_id: UUID,
        slug: str,
    ) -> Project | None:
        result = await self.db.execute(
            select(Project).where(
                Project.organization_id == organization_id,
                Project.slug == slug,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_organization(
        self,
        organization_id: UUID,
    ) -> list[Project]:
        result = await self.db.execute(
            select(Project)
            .where(Project.organization_id == organization_id)
            .order_by(Project.created_at.desc())
        )
        return list(result.scalars().all())

    async def update(self, project: Project) -> Project:
        await self.db.flush()
        await self.db.refresh(project)
        return project

    async def delete(self, project: Project) -> None:
        await self.db.delete(project)
        await self.db.flush()

    async def create_environment(
        self,
        environment: Environment,
    ) -> Environment:
        self.db.add(environment)
        await self.db.flush()
        await self.db.refresh(environment)
        return environment

    async def get_environment(
        self,
        project_id: UUID,
        name: str,
    ) -> Environment | None:
        result = await self.db.execute(
            select(Environment).where(
                Environment.project_id == project_id,
                Environment.name == name,
            )
        )
        return result.scalar_one_or_none()

    async def get_environments(
        self,
        project_id: UUID,
    ) -> list[Environment]:
        result = await self.db.execute(
            select(Environment)
            .where(Environment.project_id == project_id)
            .order_by(Environment.created_at.asc())
        )
        return list(result.scalars().all())

    async def get_environment_by_id(
        self,
        project_id: UUID,
        environment_id: UUID,
    ) -> Environment | None:
        result = await self.db.execute(
            select(Environment).where(
                Environment.project_id == project_id,
                Environment.id == environment_id,
            )
        )
        return result.scalar_one_or_none()
