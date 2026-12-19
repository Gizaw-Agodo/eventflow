from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.modules.authorization.service import AuthorizationService
from app.modules.endpoints.models import Endpoint
from app.modules.endpoints.repository import EndpointRepository
from app.modules.endpoints.schemas import EndpointCreate, EndpointUpdate
from app.modules.projects.repository import ProjectRepository
from app.modules.users.models import User
from app.core.url_validation import validate_webhook_url


class EndpointService:
    def __init__(
        self,
        db: AsyncSession,
        repository: EndpointRepository,
        project_repository: ProjectRepository,
        authorization_service: AuthorizationService,
        current_user: User,
    ):
        self.db = db
        self.repository = repository
        self.project_repository = project_repository
        self.authorization_service = authorization_service
        self.current_user = current_user

    async def _get_environment(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
    ):
        await self.authorization_service.require_organization_member(
            organization_id=organization_id,
            user=self.current_user,
        )

        project = await self.project_repository.get_by_id(project_id)

        if not project or project.organization_id != organization_id:
            raise NotFoundException("Project not found")

        environment = await self.project_repository.get_environment_by_id(
            project_id=project_id,
            environment_id=environment_id,
        )

        if not environment:
            raise NotFoundException("Environment not found")

        return environment

    async def _get_endpoint(
        self,
        environment_id: UUID,
        endpoint_id: UUID,
    ) -> Endpoint:
        endpoint = await self.repository.get_by_id(endpoint_id)

        if not endpoint or endpoint.environment_id != environment_id:
            raise NotFoundException("Endpoint not found")

        return endpoint

    async def create(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        payload: EndpointCreate,
    ) -> Endpoint:
        try:
            await self._get_environment(
                organization_id=organization_id,
                project_id=project_id,
                environment_id=environment_id,
            )

            await validate_webhook_url(str(payload.url))

            endpoint = Endpoint(
                environment_id=environment_id,
                name=payload.name,
                url=str(payload.url),
            )

            result = await self.repository.create(endpoint)

            await self.db.commit()
            return result

        except Exception:
            await self.db.rollback()
            raise

    async def get_all(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
    ) -> list[Endpoint]:
        await self._get_environment(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
        )

        return await self.repository.get_by_environment(environment_id)

    async def get_by_id(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
    ) -> Endpoint:
        await self._get_environment(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
        )

        return await self._get_endpoint(
            environment_id=environment_id,
            endpoint_id=endpoint_id,
        )

    async def update(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
        payload: EndpointUpdate,
    ) -> Endpoint:
        try:
            await self._get_environment(
                organization_id=organization_id,
                project_id=project_id,
                environment_id=environment_id,
            )

            endpoint = await self._get_endpoint(
                environment_id=environment_id,
                endpoint_id=endpoint_id,
            )

            update_data = payload.model_dump(exclude_unset=True)

            if "url" in update_data and update_data["url"] is not None:
                await validate_webhook_url(str(payload.url))
                update_data["url"] = str(update_data["url"])

            for field, value in update_data.items():
                setattr(endpoint, field, value)

            result = await self.repository.update(endpoint)

            await self.db.commit()
            return result

        except Exception:
            await self.db.rollback()
            raise

    async def set_active(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
        is_active: bool,
    ) -> Endpoint:
        try:
            await self._get_environment(
                organization_id=organization_id,
                project_id=project_id,
                environment_id=environment_id,
            )

            endpoint = await self._get_endpoint(
                environment_id=environment_id,
                endpoint_id=endpoint_id,
            )

            endpoint.is_active = is_active

            result = await self.repository.update(endpoint)

            await self.db.commit()
            return result

        except Exception:
            await self.db.rollback()
            raise

    async def delete(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
    ) -> None:
        try:
            await self._get_environment(
                organization_id=organization_id,
                project_id=project_id,
                environment_id=environment_id,
            )

            endpoint = await self._get_endpoint(
                environment_id=environment_id,
                endpoint_id=endpoint_id,
            )

            await self.repository.delete(endpoint)

            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise
