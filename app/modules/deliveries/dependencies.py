from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.deliveries.attempt_repository import (
    DeliveryAttemptRepository,
)
from app.modules.deliveries.repository import DeliveryRepository
from app.modules.deliveries.service import DeliveryService


def get_delivery_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DeliveryService:
    return DeliveryService(
        db=db,
        delivery_repository=DeliveryRepository(db),
        attempt_repository=DeliveryAttemptRepository(db),
    )