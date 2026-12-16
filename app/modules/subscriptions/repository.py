from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.subscriptions.models import EndpointSubscription


class SubscriptionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        subscription: EndpointSubscription,
    ) -> EndpointSubscription:
        self.db.add(subscription)
        await self.db.flush()
        await self.db.refresh(subscription)

        return subscription

    async def get_by_id(
        self,
        subscription_id: UUID,
    ) -> EndpointSubscription | None:
        result = await self.db.execute(
            select(EndpointSubscription).where(
                EndpointSubscription.id == subscription_id
            )
        )
 
        return result.scalar_one_or_none()

    async def get_by_endpoint(
        self,
        endpoint_id: UUID,
    ) -> list[EndpointSubscription]:
        result = await self.db.execute(
            select(EndpointSubscription)
            .where(EndpointSubscription.endpoint_id == endpoint_id)
            .order_by(EndpointSubscription.created_at.desc())
        )

        return list(result.scalars().all())

    async def get_by_event_type(
        self,
        environment_id: UUID,
        event_type: str,
    ) -> list[EndpointSubscription]:
        from app.modules.endpoints.models import Endpoint

        result = await self.db.execute(
            select(EndpointSubscription)
            .join(
                Endpoint,
                Endpoint.id == EndpointSubscription.endpoint_id,
            )
            .where(
                Endpoint.environment_id == environment_id,
                Endpoint.is_active.is_(True),
                EndpointSubscription.event_type == event_type,
            )
        )

        return list(result.scalars().all())

    async def delete(
        self,
        subscription: EndpointSubscription,
    ) -> None:
        await self.db.delete(subscription)
        await self.db.flush()
