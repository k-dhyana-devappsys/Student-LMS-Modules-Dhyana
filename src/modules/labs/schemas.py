"""Labs schemas — Pydantic models for lab sessions, configurations, and sandbox status.

Defines the data shapes for lab provisioning and lifecycle management.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel


class LabConfigSchema(BaseModel):
    """Schema for lab environment configuration.

    TODO: Add resource limits (CPU, memory, disk), network policies.
    """

    technology: str = "java"  # java | dotnet | kubernetes | python | nodejs | etc.
    sandbox_mode: str = "remote"  # remote | local
    image: str = ""  # Docker image to use
    cpu_limit: str = "1"
    memory_limit: str = "2Gi"
    disk_limit: str = "10Gi"
    timeout_minutes: int = 60
    environment_vars: dict[str, str] = {}


class LabSessionSchema(BaseModel):
    """Schema for a lab session in API responses.

    TODO: Add connection URL, credentials, resource usage metrics.
    """

    id: uuid.UUID | None = None
    user_id: uuid.UUID
    template_id: uuid.UUID
    status: str = "provisioning"  # provisioning | running | stopped | expired | error
    sandbox_mode: str = "remote"
    connection_url: str | None = None
    container_id: str | None = None
    started_at: datetime | None = None
    expires_at: datetime | None = None
    technology: str = ""


class SandboxStatusSchema(BaseModel):
    """Schema for sandbox container health/status response.

    TODO: Add resource usage (CPU%, memory%, disk%), logs tail.
    """

    session_id: uuid.UUID
    status: str = "unknown"
    is_healthy: bool = False
    cpu_usage_percent: float = 0.0
    memory_usage_percent: float = 0.0
    time_remaining_seconds: int = 0
    last_heartbeat: datetime | None = None


class LabTemplateSchema(BaseModel):
    """Schema for lab template metadata.

    TODO: Add difficulty, estimated duration, prerequisites.
    """

    id: uuid.UUID | None = None
    name: str
    description: str | None = None
    technology: str = ""
    difficulty: str = "beginner"
    estimated_minutes: int = 60
    config: LabConfigSchema | None = None
