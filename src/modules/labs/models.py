"""Labs domain models — SQLAlchemy models for lab sessions, templates, and environments.

Defines the persistence layer for lab sandbox management including session tracking,
template definitions, and environment configurations with support for both
remote (Docker/Theia) and local execution modes.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.shared.base_model import BaseModel


class LabTemplate(BaseModel):
    """Lab template — reusable definition for a hands-on lab exercise.

    TODO: Add version tracking, instructor ownership, prerequisite labs.
    """

    __tablename__ = "lab_templates"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    technology: Mapped[str] = mapped_column(String(50), nullable=False)  # java | dotnet | kubernetes | etc.
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner", nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    docker_image: Mapped[str] = mapped_column(String(300), nullable=False)
    default_sandbox_mode: Mapped[str] = mapped_column(String(20), default="remote", nullable=False)
    config: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    lesson_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lessons.id"), nullable=True
    )


class LabEnvironment(BaseModel):
    """Lab environment configuration — defines resource limits and settings.

    TODO: Add network policies, volume mounts, secret injection.
    """

    __tablename__ = "lab_environments"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    cpu_limit: Mapped[str] = mapped_column(String(20), default="1", nullable=False)
    memory_limit: Mapped[str] = mapped_column(String(20), default="2Gi", nullable=False)
    disk_limit: Mapped[str] = mapped_column(String(20), default="10Gi", nullable=False)
    environment_vars: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class LabSession(BaseModel):
    """Active lab session — tracks a learner's running sandbox instance.

    TODO: Add work snapshot URL, resource usage metrics, heartbeat tracking.
    """

    __tablename__ = "lab_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    template_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lab_templates.id"), nullable=False
    )
    environment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lab_environments.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(20), default="provisioning", nullable=False)
    sandbox_mode: Mapped[str] = mapped_column(String(20), default="remote", nullable=False)
    technology: Mapped[str] = mapped_column(String(50), nullable=False)
    container_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    connection_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    stopped_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_heartbeat: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    work_snapshot_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
