"""Labs repository — data access layer for lab-related models.

Extends BaseRepository with lab-specific queries such as active session lookup,
expired session discovery, and template management.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.base_repository import BaseRepository
from src.modules.labs.models import LabSession


class LabRepository(BaseRepository[LabSession]):
    """Repository for lab-related database operations.

    TODO: Add methods for active session queries, template lookups, resource tracking.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, LabSession)

    async def get_active_session(self, user_id, template_id=None) -> LabSession | None:
        """Find an active lab session for a user, optionally filtered by template.

        TODO: Query sessions with status in ('provisioning', 'running').
        """
        # TODO: Implement query
        ...

    async def get_expired_sessions(self) -> list:
        """Find all sessions past their expiration time that are still running.

        TODO: Query where expires_at < now() and status = 'running'.
        """
        # TODO: Implement expired session query
        ...

    async def get_sessions_by_user(self, user_id, include_stopped: bool = False) -> list:
        """List all lab sessions for a user.

        TODO: Filter by status, order by started_at desc.
        """
        # TODO: Implement user session query
        ...

    async def count_active_sessions(self) -> int:
        """Count total active sessions across all users (for resource monitoring).

        TODO: Count sessions with status 'running'.
        """
        # TODO: Implement count query
        ...
