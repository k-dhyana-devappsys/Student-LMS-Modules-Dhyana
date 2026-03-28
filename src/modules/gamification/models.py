"""Gamification domain models — SQLAlchemy models for XP, achievements, leaderboards, and challenges.

Defines the persistence layer for the gamification system including XP ledger,
achievement definitions, leaderboard snapshots, and time-limited challenges.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.shared.base_model import BaseModel


class XPTransaction(BaseModel):
    """XP transaction record — immutable ledger of XP gains and losses.

    TODO: Add source entity reference (lesson_id, course_id, etc.).
    """

    __tablename__ = "xp_transactions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    source_event: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
<<<<<<< HEAD
    extended_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
=======
    metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
>>>>>>> 3c40219 (chore: initial commit)
    awarded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Achievement(BaseModel):
    """Achievement definition — describes an unlockable achievement.

    TODO: Add tiered achievements (bronze, silver, gold), hidden achievements.
    """

    __tablename__ = "achievements"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    criteria: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class UserAchievement(BaseModel):
    """Record of an achievement unlocked by a user.

    TODO: Add progress tracking for multi-step achievements.
    """

    __tablename__ = "user_achievements"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    achievement_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("achievements.id"), nullable=False
    )
    unlocked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    progress: Mapped[dict | None] = mapped_column(JSONB, nullable=True)


class Leaderboard(BaseModel):
    """Leaderboard snapshot — pre-computed ranking data.

    TODO: Add scope filtering (global, org, cohort), time periods.
    """

    __tablename__ = "leaderboards"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    scope: Mapped[str] = mapped_column(String(50), default="global", nullable=False)
    scope_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    period: Mapped[str] = mapped_column(String(20), default="all_time", nullable=False)
    total_xp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    level: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    snapshot_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Challenge(BaseModel):
    """Time-limited challenge — gamification events with deadlines and rewards.

    TODO: Add participation tracking, team challenges.
    """

    __tablename__ = "challenges"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    criteria: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    xp_reward: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    max_participants: Mapped[int | None] = mapped_column(Integer, nullable=True)
