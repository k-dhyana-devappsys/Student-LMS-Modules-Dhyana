"""Enrollment domain models — SQLAlchemy models for enrollments, waitlists, and rules.

Defines the persistence layer for tracking learner enrollment in courses,
waitlist management, and automatic enrollment rules.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.shared.base_model import BaseModel


class Enrollment(BaseModel):
    """Enrollment record linking a learner to a course.

    TODO: Add relationships to User, Course, progress tracking.
    """

    __tablename__ = "enrollments"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    enrollment_type: Mapped[str] = mapped_column(String(20), default="self", nullable=False)
    enrolled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    progress_percentage: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)


class Waitlist(BaseModel):
    """Waitlist entry for courses at capacity.

    TODO: Add notification preference, auto-enroll flag.
    """

    __tablename__ = "waitlists"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    is_notified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class EnrollmentRule(BaseModel):
    """Automatic enrollment rule — triggers enrollment based on conditions.

    TODO: Add rule engine for condition evaluation (org, role, cohort based).
    """

    __tablename__ = "enrollment_rules"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False
    )
    conditions: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
