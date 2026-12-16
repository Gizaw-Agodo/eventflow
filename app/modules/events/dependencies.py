from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.events.repository import EventRepository
from app.modules.events.service import EventService


def get_event_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> EventService:
    return EventService(
        db=db,
        repository=EventRepository(db),
    )