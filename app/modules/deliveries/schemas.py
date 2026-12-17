from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.modules.deliveries.models import DeliveryStatus


class DeliveryResponse(BaseModel):
    id: UUID
    event_id: UUID
    endpoint_id: UUID | None
    endpoint_url: str
    status: DeliveryStatus
    attempt_count: int
    next_attempt_at: datetime
    last_attempt_at: datetime | None
    response_status_code: int | None
    last_error: str | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)