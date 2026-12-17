from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.events.repository import EventRepository
from app.modules.events.service import EventService
from app.modules.subscriptions.repository import SubscriptionRepository
from app.modules.deliveries.repository import DeliveryRepository


def get_event_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> EventService:
    return EventService(
        db=db,
        event_repository=EventRepository(db),
        subscription_repository=SubscriptionRepository(db),
        delivery_repository=DeliveryRepository(db),
    )
