"""Enrollment schemas — Pydantic models for enrollment and waitlist data.

Defines request/response shapes for enrollment management endpoints.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class EnrollmentSchema(BaseModel):
    """Schema for enrollment data in API responses.

    TODO: Add progress_percentage, completion_date fields.
    """

    id: uuid.UUID | None = None
    user_id: uuid.UUID
    course_id: uuid.UUID
    status: str = "active"  # active | completed | dropped | expired
    enrolled_at: datetime | None = None
    completed_at: datetime | None = None
    progress_percentage: float = 0.0


class EnrollRequest(BaseModel):
    """Schema for enrollment requests.

    TODO: Add payment_token for paid courses.
    """

    user_id: uuid.UUID
    course_id: uuid.UUID
    enrollment_type: str = "self"  # self | admin | auto


class WaitlistEntry(BaseModel):
    """Schema for waitlist entries.

    TODO: Add estimated_wait_time, notification preferences.
    """

    id: uuid.UUID | None = None
    user_id: uuid.UUID
    course_id: uuid.UUID
    position: int = 0
    added_at: datetime | None = None


class BulkEnrollRequest(BaseModel):
    """Schema for bulk enrollment requests.

    TODO: Add course_ids for multi-course enrollment.
    """

    user_ids: list[uuid.UUID]
    course_id: uuid.UUID
    enrollment_type: str = "admin"
