"""Pydantic base schemas for request/response patterns."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    """Base schema with common config."""

    model_config = ConfigDict(from_attributes=True)


class TimestampSchema(BaseSchema):
    """Schema with timestamp fields for responses."""

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class PaginationParams(BaseSchema):
    """Query params for paginated endpoints."""

    page: int = 1
    page_size: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"  # asc | desc


class PaginatedResponse[T](BaseSchema):
    """Generic paginated response envelope."""

    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class ApiResponse[T](BaseSchema):
    """Standard API response envelope."""

    success: bool = True
    data: T | None = None
    message: str = ""
