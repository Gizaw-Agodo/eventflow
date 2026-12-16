from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.events.models import Event


class EventRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, event: Event) -> Event:
        self.db.add(event)
        await self.db.flush()
        await self.db.refresh(event)

        return event

    async def get_by_id(self, event_id: UUID) -> Event | None:
        result = await self.db.execute(
            select(Event).where(Event.id == event_id)
        )

        return result.scalar_one_or_none()

    async def get_by_idempotency_key(
        self,
        environment_id: UUID,
        idempotency_key: str,
    ) -> Event | None:
        result = await self.db.execute(
            select(Event).where(
                Event.environment_id == environment_id,
                Event.idempotency_key == idempotency_key,
            )
        )

        return result.scalar_one_or_none()

    async def get_by_environment(
        self,
        environment_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Event]:
        result = await self.db.execute(
            select(Event)
            .where(Event.environment_id == environment_id)
            .order_by(Event.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all())