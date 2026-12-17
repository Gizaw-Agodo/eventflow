
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.deliveries.models import DeliveryAttempt


class DeliveryAttemptRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        attempt: DeliveryAttempt,
    ) -> DeliveryAttempt:
        self.db.add(attempt)
        await self.db.flush()
        return attempt

    async def get_by_delivery(
        self,
        delivery_id: UUID,
    ) -> list[DeliveryAttempt]:
        result = await self.db.execute(
            select(DeliveryAttempt)
            .where(DeliveryAttempt.delivery_id == delivery_id)
            .order_by(DeliveryAttempt.attempt_number.asc())
        )

        return list(result.scalars().all())
