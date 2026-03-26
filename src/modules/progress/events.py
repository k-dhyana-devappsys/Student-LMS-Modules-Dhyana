"""Progress domain events — published when learning milestones are reached.

These events trigger downstream effects in gamification, notifications,
and analytics modules.
"""

import uuid

from src.shared.events.base_event import BaseEvent


class LessonCompleted(BaseEvent):
    """Emitted when a learner completes a lesson.

    TODO: Include lesson metadata for analytics.
    """

    event_type: str = "progress.lesson_completed"
    user_id: uuid.UUID
    lesson_id: uuid.UUID
    course_id: uuid.UUID
    time_spent_seconds: int = 0


class CourseCompleted(BaseEvent):
    """Emitted when a learner completes all required lessons in a course.

    TODO: Trigger certificate generation, badge evaluation.
    """

    event_type: str = "progress.course_completed"
    user_id: uuid.UUID
    course_id: uuid.UUID
    completion_date: str = ""


class BadgeEarned(BaseEvent):
    """Emitted when a learner earns a new badge.

    TODO: Include badge metadata for notification content.
    """

    event_type: str = "progress.badge_earned"
    user_id: uuid.UUID
    badge_id: uuid.UUID
    badge_name: str = ""
