from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, JsonValue


class EventCreate(BaseModel):
    event_type: str = Field(min_length=1, max_length=255)
    payload: JsonValue
    metadata: JsonValue | None = None
    idempotency_key: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )


class EventResponse(BaseModel):
    id: UUID
    environment_id: UUID
    api_key_id: UUID | None
    event_type: str
    payload: JsonValue
    metadata: JsonValue | None = Field(
        default=None,
        validation_alias="metadata_",
    )
    idempotency_key: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)