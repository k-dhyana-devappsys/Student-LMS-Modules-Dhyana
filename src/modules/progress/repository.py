"""Progress repository — data access layer for progress-related models.

Extends BaseRepository with progress-specific queries such as aggregation,
badge criteria checks, and streak calculations.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.base_repository import BaseRepository
from src.modules.progress.models import CourseProgress


class ProgressRepository(BaseRepository[CourseProgress]):
    """Repository for progress-related database operations.

    TODO: Add methods for lesson progress queries, badge checks, streak updates.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, CourseProgress)

    async def get_lesson_progress(self, user_id, lesson_id):
        """Fetch a learner's progress for a specific lesson.

        TODO: Query LessonProgress by user_id and lesson_id.
        """
        # TODO: Implement query
        ...

    async def get_course_completion(self, user_id, course_id) -> float:
        """Calculate completion percentage for a user in a course.

        TODO: Aggregate lesson progress, compute weighted percentage.
        """
        # TODO: Implement aggregation
        ...

    async def get_earned_badges(self, user_id) -> list:
        """Fetch all badges earned by a user.

        TODO: Join UserBadge with Badge, order by earned_at.
        """
        # TODO: Implement badge query
        ...

    async def update_streak(self, user_id, activity_date) -> None:
        """Update or create a streak record for a user.

        TODO: Check last activity, increment or reset streak.
        """
        # TODO: Implement streak update
        ...
