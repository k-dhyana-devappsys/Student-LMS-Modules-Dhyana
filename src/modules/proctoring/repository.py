"""Proctoring repository — data access layer for proctoring-related models.

Extends BaseRepository with proctoring-specific queries such as active session
lookup, violation aggregation, and integrity score calculation.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.base_repository import BaseRepository
from src.modules.proctoring.models import ProctoringSession


class ProctoringRepository(BaseRepository[ProctoringSession]):
    """Repository for proctoring-related database operations.

    TODO: Add methods for violation queries, integrity scoring, config lookup.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ProctoringSession)

    async def get_active_session(self, user_id, exam_id) -> ProctoringSession | None:
        """Find an active proctoring session for a user and exam.

        TODO: Query sessions with status = 'active'.
        """
        # TODO: Implement query
        ...

    async def get_violations(self, session_id) -> list:
        """List all violations for a proctoring session.

        TODO: Order by detected_at, include severity classification.
        """
        # TODO: Implement violation query
        ...

    async def count_violations_by_severity(self, session_id) -> dict:
        """Count violations grouped by severity for a session.

        TODO: Use GROUP BY query, return {severity: count}.
        """
        # TODO: Implement aggregation
        ...

    async def get_config_for_exam(self, exam_id) -> dict | None:
        """Load the proctoring configuration for an exam.

        TODO: Query ProctoringConfig by exam_id.
        """
        # TODO: Implement config lookup
        ...
