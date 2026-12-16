from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.modules.authorization.service import AuthorizationService
from app.modules.endpoints.repository import EndpointRepository
from app.modules.projects.repository import ProjectRepository
from app.modules.subscriptions.models import EndpointSubscription
from app.modules.subscriptions.repository import SubscriptionRepository
from app.modules.subscriptions.schemas import SubscriptionCreate
from app.modules.users.models import User


class SubscriptionService:
    def __init__(
        self,
        db: AsyncSession,
        repository: SubscriptionRepository,
        endpoint_repository: EndpointRepository,
        project_repository: ProjectRepository,
        authorization_service: AuthorizationService,
        current_user: User,
    ):
        self.db = db
        self.repository = repository
        self.endpoint_repository = endpoint_repository
        self.project_repository = project_repository
        self.authorization_service = authorization_service
        self.current_user = current_user

    async def _get_endpoint(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
        allowed_roles: set[str] | None = None,
    ):
        if allowed_roles is not None:
            await self.authorization_service.require_organization_roles(
                organization_id=organization_id,
                user=self.current_user,
                allowed_roles=allowed_roles,
            )
        else:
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

        endpoint = await self.endpoint_repository.get_by_id(endpoint_id)

        if not endpoint or endpoint.environment_id != environment_id:
            raise NotFoundException("Endpoint not found")

        return endpoint

    async def create(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
        payload: SubscriptionCreate,
    ) -> EndpointSubscription:
        await self._get_endpoint(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
            endpoint_id=endpoint_id,
            allowed_roles={"owner", "admin", "developer"},
        )

        try:
            existing = await self.repository.get_by_endpoint(endpoint_id)

            if any(
                subscription.event_type == payload.event_type
                for subscription in existing
            ):
                raise ConflictException(
                    "Endpoint is already subscribed to this event type"
                )

            subscription = EndpointSubscription(
                endpoint_id=endpoint_id,
                event_type=payload.event_type,
            )

            result = await self.repository.create(subscription)

            await self.db.commit()

            return result

        except IntegrityError:
            await self.db.rollback()
            raise ConflictException(
                "Endpoint is already subscribed to this event type"
            )

        except Exception:
            await self.db.rollback()
            raise

    async def get_all(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
    ) -> list[EndpointSubscription]:
        await self._get_endpoint(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
            endpoint_id=endpoint_id,
        )

        return await self.repository.get_by_endpoint(endpoint_id)

    async def delete(
        self,
        organization_id: UUID,
        project_id: UUID,
        environment_id: UUID,
        endpoint_id: UUID,
        subscription_id: UUID,
    ) -> None:
        await self._get_endpoint(
            organization_id=organization_id,
            project_id=project_id,
            environment_id=environment_id,
            endpoint_id=endpoint_id,
            allowed_roles={"owner", "admin", "developer"},
        )

        subscription = await self.repository.get_by_id(subscription_id)

        if not subscription or subscription.endpoint_id != endpoint_id:
            raise NotFoundException("Subscription not found")

        try:
            await self.repository.delete(subscription)
            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise