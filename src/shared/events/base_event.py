"""Base domain event — all module events inherit from this."""

import uuid
from datetime import UTC, datetime

from pydantic import BaseModel, Field


class BaseEvent(BaseModel):
    """Base class for all domain events published to the event bus."""

    event_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    event_type: str = ""
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    aggregate_id: uuid.UUID | None = None
    version: int = 1
