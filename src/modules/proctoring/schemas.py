"""Proctoring schemas — Pydantic models for sessions, violations, and configuration.

Defines the data shapes for exam proctoring management and violation tracking.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class ProctoringConfigSchema(BaseModel):
    """Schema for proctoring configuration settings.

    TODO: Add browser lockdown settings, webcam requirements.
    """

    exam_id: uuid.UUID
    kiosk_mode: bool = True
    ai_agent_blocked: bool = True
    full_intellisense: bool = False
    allow_copy_paste: bool = False
    allow_external_urls: bool = False
    webcam_required: bool = False
    screen_recording: bool = False
    heartbeat_interval_seconds: int = 30
    max_violations_before_termination: int = 3


class ProctoringSessionSchema(BaseModel):
    """Schema for a proctoring session in API responses.

    TODO: Add integrity score calculation.
    """

    id: uuid.UUID | None = None
    user_id: uuid.UUID
    exam_id: uuid.UUID
    assessment_id: uuid.UUID | None = None
    status: str = "active"  # active | completed | terminated | suspended
    kiosk_mode: bool = True
    ai_agent_blocked: bool = True
    started_at: datetime | None = None
    ended_at: datetime | None = None
    violation_count: int = 0
    integrity_score: float = 100.0


class ViolationSchema(BaseModel):
    """Schema for a proctoring violation event.

    TODO: Add evidence attachment (screenshot URL, keystroke log).
    """

    id: uuid.UUID | None = None
    session_id: uuid.UUID
    violation_type: str  # tab_switch | copy_paste | ai_agent | screen_share | idle | other
    severity: str = "warning"  # info | warning | critical
    description: str | None = None
    evidence_url: str | None = None
    detected_at: datetime | None = None


class HeartbeatPayload(BaseModel):
    """Schema for heartbeat data sent from the proctored client.

    TODO: Add browser fingerprint, focus state.
    """

    session_id: uuid.UUID
    timestamp: datetime
    is_focused: bool = True
    active_window_title: str | None = None
    metadata: dict | None = None


class StartSessionRequest(BaseModel):
    """Schema for starting a proctoring session.

    TODO: Add system check results (browser, webcam, network).
    """

    exam_id: uuid.UUID
    assessment_id: uuid.UUID | None = None
    user_id: uuid.UUID
    config_overrides: dict | None = None
