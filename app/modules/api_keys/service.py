from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.api_key_security import generate_api_key
from app.core.exceptions import (
    ConflictException,
    NotFoundException,
)
from app.modules.api_keys.models import APIKey
from app.modules.api_keys.repository import APIKeyRepository
from app.modules.api_keys.schemas import (
    APIKeyCreate,
    APIKeyCreateResponse,
)

from app.modules.projects.repository import ProjectRepository
from app.modules.users.models import User
from app.modules.authorization.service import AuthorizationService


class APIKeyService:

    def __init__(
        self,
        db: AsyncSession,
        repository: APIKeyRepository,
        project_repository: ProjectRepository,
        authorization_service: AuthorizationService,
        current_user: User,
    ):
        self.db = db
        self.repository = repository
        self.project_repository = project_repository
        self.current_user = current_user
        self.authorization_service = authorization_service

    async def _get_environment(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
    ):
        await self.authorization_service.require_organization_member(
            organization_id, self.current_user
        )

        project = await self.project_repository.get_by_id(project_id)

        if not project or project.organization_id != organization_id:
            raise NotFoundException("Project not found")

        environment = await self.project_repository.get_environment_by_id(
            project_id=project_id, environment_id=environment_id
        )

        if not environment or environment.id != environment_id:
            raise NotFoundException("Environment not found")

        return environment

    async def create(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        data: APIKeyCreate,
    ) -> APIKeyCreateResponse:
        environment = await self._get_environment(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
        )

        environment_name = environment.name

        raw_key, key_prefix, key_hash = generate_api_key(environment=environment_name)

        api_key = APIKey(
            environment_id=environment.id,
            name=data.name,
            key_prefix=key_prefix,
            key_hash=key_hash,
        )

        try:
            result = await self.repository.create(api_key)
            await self.db.commit()
            await self.db.refresh(result)

            return APIKeyCreateResponse(
                id=result.id,
                name=result.name,
                key=raw_key,
                key_prefix=result.key_prefix,
                environment_id=result.environment_id,
                created_at=result.created_at,
            )

        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictException("API key already exists") from exc

        except Exception:
            await self.db.rollback()
            raise

    async def get_all(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
    ) -> list[APIKey]:
        environment = await self._get_environment(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
        )

        return await self.repository.get_by_environment(environment.id)

    async def revoke(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        api_key_id: UUID,
    ) -> APIKey:
        environment = await self._get_environment(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
        )

        api_key = await self.repository.get_by_id(api_key_id)

        if not api_key or api_key.environment_id != environment.id:
            raise NotFoundException("API key not found")

        if api_key.revoked_at is not None:
            raise ConflictException("API key has already been revoked")

        try:
            result = await self.repository.revoke(api_key)
            await self.db.commit()
            await self.db.refresh(result)

            return result

        except Exception:
            await self.db.rollback()
            raise
