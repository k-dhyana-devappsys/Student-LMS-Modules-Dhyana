"""Proctoring domain events — published when proctoring session lifecycle changes occur.

These events are consumed by analytics, notification, and audit modules to
track exam integrity and trigger alerts.
"""

import uuid

from src.shared.events.base_event import BaseEvent


class ProctoringStarted(BaseEvent):
    """Emitted when a proctoring session begins.

    TODO: Include exam metadata, kiosk mode settings.
    """

    event_type: str = "proctoring.session_started"
    user_id: uuid.UUID
    session_id: uuid.UUID
    exam_id: uuid.UUID
    kiosk_mode: bool = True


class ViolationDetected(BaseEvent):
    """Emitted when a proctoring violation is detected.

    TODO: Include severity for alert routing (critical -> immediate notification).
    """

    event_type: str = "proctoring.violation_detected"
    user_id: uuid.UUID
    session_id: uuid.UUID
    violation_type: str = ""
    severity: str = "warning"


class ProctoringEnded(BaseEvent):
    """Emitted when a proctoring session ends (normally or by termination).

    TODO: Include final integrity score, violation summary.
    """

    event_type: str = "proctoring.session_ended"
    user_id: uuid.UUID
    session_id: uuid.UUID
    integrity_score: float = 100.0
    violation_count: int = 0
    termination_reason: str = ""  # normal | max_violations | manual
