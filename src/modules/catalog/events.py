"""Catalog domain events — published when catalog content changes occur.

These events are consumed by search indexing, notification, and analytics
modules to keep downstream systems in sync.
"""

import uuid

from src.shared.events.base_event import BaseEvent


class CoursePublished(BaseEvent):
    """Emitted when a course transitions from draft to published state.

    TODO: Include course metadata for search indexing.
    """

    event_type: str = "catalog.course_published"
    course_id: uuid.UUID
    title: str = ""
    category: str | None = None


class CourseUnpublished(BaseEvent):
    """Emitted when a course is reverted to draft state.

    TODO: Trigger search index removal, learner notification.
    """

    event_type: str = "catalog.course_unpublished"
    course_id: uuid.UUID


class LessonUpdated(BaseEvent):
    """Emitted when a lesson's content is modified.

    TODO: Include diff summary for audit trail.
    """

    event_type: str = "catalog.lesson_updated"
    lesson_id: uuid.UUID
    course_id: uuid.UUID
    changed_fields: list[str] = []
