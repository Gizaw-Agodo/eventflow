from uuid import UUID
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta, timezone

from sqlalchemy import or_, select
from app.modules.deliveries.models import Delivery, DeliveryStatus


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
            select(Delivery).where(Delivery.id == delivery_id)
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

    async def claim_pending(
        self,
        batch_size: int = 10,
        lease_duration_seconds: int = 60,
    ) -> list[Delivery]:
        now = datetime.now(timezone.utc)

        result = await self.db.execute(
            select(Delivery)
            .where(
                or_(
                    (
                        (Delivery.status == "pending")
                        & (Delivery.next_attempt_at <= now)
                    ),

                    # Failed deliveries waiting for retry
                    ((Delivery.status == "failed") 
                     & (Delivery.next_attempt_at <= now)
                     ),

                    (
                        (Delivery.status == "processing")
                        & (Delivery.lease_expires_at <= now)
                    ),
                )
            )
            .order_by(
                Delivery.next_attempt_at.asc(),
                Delivery.created_at.asc(),
            )
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        )

        deliveries = list(result.scalars().all())

        for delivery in deliveries:
            delivery.status = "processing"
            delivery.locked_at = now
            delivery.lease_expires_at = now + timedelta(seconds=lease_duration_seconds)
            delivery.lease_token = uuid.uuid4()

        await self.db.flush()

        return deliveries

    async def release_claim(
        self,
        delivery_id: uuid.UUID,
        lease_token: uuid.UUID,
        delay_seconds: int = 5,
    ) -> bool:
        result = await self.db.execute(
            select(Delivery)
            .where(Delivery.id == delivery_id)
            .with_for_update()
        )
        delivery = result.scalar_one_or_none()

        if (
            delivery is None
            or delivery.status != DeliveryStatus.PROCESSING.value
            or delivery.lease_token != lease_token
        ):
            return False

        now = datetime.now(timezone.utc)

        delivery.status = DeliveryStatus.PENDING.value
        delivery.next_attempt_at = now + timedelta(
            seconds=delay_seconds
        )
        delivery.last_error = "Worker failed before completing delivery"
        delivery.locked_at = None
        delivery.lease_expires_at = None
        delivery.lease_token = None

        await self.db.commit()

        return True