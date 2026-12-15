from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class EndpointCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    url: HttpUrl


class EndpointUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    url: HttpUrl | None = None


class EndpointResponse(BaseModel):
    id: UUID
    environment_id: UUID
    name: str
    url: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)