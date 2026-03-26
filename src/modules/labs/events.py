"""Labs domain events — published when lab session lifecycle changes occur.

These events are consumed by analytics, gamification, and notification modules
to track lab usage and trigger related workflows.
"""

import uuid

from src.shared.events.base_event import BaseEvent


class LabStarted(BaseEvent):
    """Emitted when a lab sandbox session is successfully provisioned and running.

    TODO: Include technology, sandbox_mode for analytics segmentation.
    """

    event_type: str = "labs.lab_started"
    user_id: uuid.UUID
    session_id: uuid.UUID
    template_id: uuid.UUID
    technology: str = ""
    sandbox_mode: str = "remote"


class LabCompleted(BaseEvent):
    """Emitted when a learner successfully completes a lab exercise.

    TODO: Include completion criteria, time spent.
    """

    event_type: str = "labs.lab_completed"
    user_id: uuid.UUID
    session_id: uuid.UUID
    template_id: uuid.UUID
    time_spent_seconds: int = 0


class LabExpired(BaseEvent):
    """Emitted when a lab session expires due to timeout.

    TODO: Distinguish between user-idle expiry and time-limit expiry.
    """

    event_type: str = "labs.lab_expired"
    user_id: uuid.UUID
    session_id: uuid.UUID
    reason: str = "timeout"
