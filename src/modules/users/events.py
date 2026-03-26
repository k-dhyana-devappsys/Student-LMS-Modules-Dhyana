"""Users domain events — published when user lifecycle changes occur.

These events are consumed by other modules (notifications, analytics, gamification)
to trigger side effects without direct coupling.
"""

import uuid

from src.shared.events.base_event import BaseEvent


class UserCreated(BaseEvent):
    """Emitted when a new user account is created.

    TODO: Include user role and organization for downstream consumers.
    """

    event_type: str = "user.created"
    user_id: uuid.UUID
    email: str
    role: str = "learner"


class ProfileUpdated(BaseEvent):
    """Emitted when a user profile is updated.

    TODO: Include changed fields for targeted processing.
    """

    event_type: str = "user.profile_updated"
    user_id: uuid.UUID
    changed_fields: list[str] = []


class UserDeactivated(BaseEvent):
    """Emitted when a user account is deactivated or soft-deleted.

    TODO: Trigger enrollment cleanup, token revocation.
    """

    event_type: str = "user.deactivated"
    user_id: uuid.UUID
    reason: str = ""
