"""Catalog repository — data access layer for catalog-related models.

Extends BaseRepository with catalog-specific queries such as course search,
module ordering, and prerequisite checks.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.base_repository import BaseRepository
from src.modules.catalog.models import Course


class CatalogRepository(BaseRepository[Course]):
    """Repository for catalog-related database operations.

    TODO: Add methods for search, prerequisite validation, and content queries.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Course)

    async def search_courses(self, query: str, filters: dict | None = None) -> list:
        """Full-text search across courses.

        TODO: Use PostgreSQL full-text search or delegate to search service.
        """
        # TODO: Implement search query
        ...

    async def get_course_with_modules(self, course_id) -> Course | None:
        """Fetch course with eager-loaded modules and lessons.

        TODO: Use selectinload/joinedload for efficient fetching.
        """
        # TODO: Implement eager loading query
        ...

    async def get_prerequisites(self, course_id) -> list:
        """Fetch all prerequisite courses for a given course.

        TODO: Return list of required course IDs with completion requirements.
        """
        # TODO: Implement prerequisite query
        ...

    async def list_published(self, offset: int = 0, limit: int = 20) -> list:
        """List only published courses.

        TODO: Filter by status='published', order by popularity/date.
        """
        # TODO: Implement published listing
        ...
