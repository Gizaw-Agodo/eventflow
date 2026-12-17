
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.deliveries.models import Delivery
from app.modules.deliveries.repository import DeliveryRepository
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import EventCreate
from app.modules.subscriptions.repository import SubscriptionRepository


class EventService:
    def __init__(
        self,
        db: AsyncSession,
        event_repository: EventRepository,
        subscription_repository: SubscriptionRepository,
        delivery_repository: DeliveryRepository,
    ):
        self.db = db
        self.event_repository = event_repository
        self.subscription_repository = subscription_repository
        self.delivery_repository = delivery_repository

    async def ingest(
        self,
        environment_id: UUID,
        api_key_id: UUID,
        payload: EventCreate,
    ) -> Event:
        try:
            # 1. Check whether this event was already accepted.
            if payload.idempotency_key:
                existing_event = (
                    await self.event_repository.get_by_idempotency_key(
                        environment_id=environment_id,
                        idempotency_key=payload.idempotency_key,
                    )
                )

                if existing_event:
                    return existing_event

            # 2. Create the event.
            event = Event(
                environment_id=environment_id,
                api_key_id=api_key_id,
                event_type=payload.event_type,
                payload=payload.payload,
                metadata_=payload.metadata,
                idempotency_key=payload.idempotency_key,
            )

            event = await self.event_repository.create(event)

            # 3. Find active endpoints subscribed to this event type.
            endpoints = (
                await self.subscription_repository.get_by_event_type(
                    environment_id=environment_id,
                    event_type=payload.event_type,
                )
            )

            # 4. Create one delivery for each matching endpoint.
            deliveries = [
                Delivery(
                    event_id=event.id,
                    endpoint_id=endpoint.id,
                    endpoint_url=str(endpoint.url),
                )
                for endpoint in endpoints
            ]

            await self.delivery_repository.create_many(deliveries)

            # 5. Commit the event and all deliveries together.
            await self.db.commit()

            return event

        except IntegrityError:
            await self.db.rollback()

            # A concurrent request may have inserted the same event.
            if payload.idempotency_key:
                existing_event = (
                    await self.event_repository.get_by_idempotency_key(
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