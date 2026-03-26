"""Progress schemas — Pydantic models for xAPI statements, progress records, and badges.

Defines the data shapes for learning progress tracking and badge assertions.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class xAPIActor(BaseModel):
    """xAPI Actor — identifies the learner performing the action.

    TODO: Support agent and group actor types.
    """

    mbox: str | None = None
    account_name: str | None = None


class xAPIVerb(BaseModel):
    """xAPI Verb — describes the action performed.

    TODO: Use standard xAPI verb IRIs.
    """

    id: str
    display: dict[str, str] = {}


class xAPIObject(BaseModel):
    """xAPI Object — the learning content that was interacted with.

    TODO: Support activity, agent, and statement ref types.
    """

    id: str
    object_type: str = "Activity"
    definition: dict | None = None


class xAPIStatement(BaseModel):
    """Schema for xAPI statements (Experience API) used for learning activity tracking.

    TODO: Add result, context, authority fields per xAPI spec.
    """

    actor: xAPIActor
    verb: xAPIVerb
    object: xAPIObject
    result: dict | None = None
    context: dict | None = None
    timestamp: datetime | None = None


class ProgressRecord(BaseModel):
    """Schema for a learner's progress on a course or lesson.

    TODO: Add time_spent, last_accessed, bookmark position.
    """

    id: uuid.UUID | None = None
    user_id: uuid.UUID
    course_id: uuid.UUID
    lesson_id: uuid.UUID | None = None
    status: str = "not_started"  # not_started | in_progress | completed
    progress_percentage: float = 0.0
    time_spent_seconds: int = 0
    last_accessed: datetime | None = None


class BadgeAssertion(BaseModel):
    """Schema for Open Badge 2.0 assertion data.

    TODO: Include issuer, criteria, evidence fields per Open Badge spec.
    """

    id: uuid.UUID | None = None
    badge_id: uuid.UUID
    user_id: uuid.UUID
    badge_name: str = ""
    badge_description: str = ""
    image_url: str | None = None
    criteria_url: str | None = None
    issued_at: datetime | None = None


class StreakInfo(BaseModel):
    """Schema for learning streak data.

    TODO: Add streak freeze/skip allowance.
    """

    current_streak: int = 0
    longest_streak: int = 0
    last_activity_date: datetime | None = None
