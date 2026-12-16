from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.modules.api_keys.dependecies import get_current_api_key
from app.modules.api_keys.models import APIKey
from app.modules.events.dependencies import get_event_service
from app.modules.events.schemas import EventCreate, EventResponse
from app.modules.events.service import EventService


router = APIRouter(
    prefix="/events",
    tags=["Events"],
)


@router.post(
    "",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=EventResponse,
)
async def ingest_event(
    payload: EventCreate,
    api_key: Annotated[APIKey, Depends(get_current_api_key)],
    service: Annotated[EventService, Depends(get_event_service)],
) -> EventResponse:
    result = await service.ingest(
        environment_id=api_key.environment_id,
        api_key_id=api_key.id,
        payload=payload,
    )

    return EventResponse.model_validate(result)