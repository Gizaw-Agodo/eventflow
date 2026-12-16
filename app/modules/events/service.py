from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import EventCreate


class EventService:
    def __init__(
        self,
        db: AsyncSession,
        repository: EventRepository,
    ):
        self.db = db
        self.repository = repository

    async def ingest(
        self,
        environment_id: UUID,
        api_key_id: UUID,
        payload: EventCreate,
    ) -> Event:
        try:
            if payload.idempotency_key:
                existing_event = (
                    await self.repository.get_by_idempotency_key(
                        environment_id=environment_id,
                        idempotency_key=payload.idempotency_key,
                    )
                )

                if existing_event:
                    return existing_event

            event = Event(
                environment_id=environment_id,
                api_key_id=api_key_id,
                event_type=payload.event_type,
                payload=payload.payload,
                metadata_=payload.metadata,
                idempotency_key=payload.idempotency_key,
            )

            result = await self.repository.create(event)

            await self.db.commit()

            return result

        except IntegrityError:
            await self.db.rollback()

            if payload.idempotency_key:
                existing_event = (
                    await self.repository.get_by_idempotency_key(
                        environment_id=environment_id,
                        idempotency_key=payload.idempotency_key,
                    )
                )

                if existing_event:
                    return existing_event

            raise

        except Exception:
            await self.db.rollback()
            raise