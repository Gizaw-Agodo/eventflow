from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.deliveries.models import Delivery


class DeliveryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        delivery: Delivery,
    ) -> Delivery:
        self.db.add(delivery)
        await self.db.flush()
        return delivery

    async def create_many(
        self,
        deliveries: list[Delivery],
    ) -> list[Delivery]:
        if not deliveries:
            return []

        self.db.add_all(deliveries)
        await self.db.flush()
        return deliveries

    async def get_by_id(
        self,
        delivery_id: UUID,
    ) -> Delivery | None:
        result = await self.db.execute(
            select(Delivery).where(
                Delivery.id == delivery_id
            )
        )
        return result.scalar_one_or_none()

    async def get_by_event(
        self,
        event_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Delivery]:
        result = await self.db.execute(
            select(Delivery)
            .where(Delivery.event_id == event_id)
            .order_by(Delivery.created_at.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_endpoint(
        self,
        endpoint_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Delivery]:
        result = await self.db.execute(
            select(Delivery)
            .where(Delivery.endpoint_id == endpoint_id)
            .order_by(Delivery.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())