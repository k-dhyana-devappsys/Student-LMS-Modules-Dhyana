"""Proctoring domain models — SQLAlchemy models for sessions, violations, and configuration.

Defines the persistence layer for exam proctoring including session tracking,
violation logging, and per-exam proctoring configuration with kiosk mode
and AI agent blocking support.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.shared.base_model import BaseModel


class ProctoringConfig(BaseModel):
    """Per-exam proctoring configuration.

    TODO: Add browser lockdown rules, allowed application whitelist.
    """

    __tablename__ = "proctoring_configs"

    exam_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, nullable=False
    )
    assessment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assessments.id"), nullable=True
    )
    kiosk_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    ai_agent_blocked: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    full_intellisense: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    allow_copy_paste: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    allow_external_urls: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    webcam_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    screen_recording: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    heartbeat_interval_seconds: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    max_violations_before_termination: Mapped[int] = mapped_column(Integer, default=3, nullable=False)


class ProctoringSession(BaseModel):
    """Active proctoring session — tracks an exam-taking session under proctoring.

    TODO: Add browser fingerprint, IP address tracking for fraud detection.
    """

    __tablename__ = "proctoring_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    exam_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    assessment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assessments.id"), nullable=True
    )
    config_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("proctoring_configs.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    kiosk_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    ai_agent_blocked: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_heartbeat: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    violation_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    integrity_score: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)


class Violation(BaseModel):
    """Proctoring violation record — logs detected violations during a session.

    TODO: Add evidence storage (screenshot URL, keystroke log).
    """

    __tablename__ = "violations"

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("proctoring_sessions.id"), nullable=False
    )
    violation_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default="warning", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
<<<<<<< HEAD
    extended_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
=======
    metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
>>>>>>> 3c40219 (chore: initial commit)
    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
