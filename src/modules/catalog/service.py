"""Catalog service — business logic for course lifecycle, search, and content organization.

Orchestrates course CRUD, publish/draft transitions, search indexing,
and prerequisite validation.
"""

from src.shared.base_service import BaseService


class CatalogService(BaseService):
    """Service layer for catalog management operations.

    TODO: Inject CatalogRepository, SearchService, EventBus.
    """

    def __init__(self) -> None:
        super().__init__()
        # TODO: Accept repository and search service dependencies

    async def create_course(self, data: dict):
        """Create a new course in draft state.

        TODO: Persist course, index in search, return created entity.
        """
        # TODO: Implement course creation
        ...

    async def publish_course(self, course_id: str) -> None:
        """Publish a course — validate completeness and transition state.

        TODO: Check modules/lessons exist, update status, emit CoursePublished event.
        """
        # TODO: Implement publish logic
        ...

    async def unpublish_course(self, course_id: str) -> None:
        """Revert course to draft state.

        TODO: Notify enrolled learners, remove from search.
        """
        # TODO: Implement unpublish
        ...

    async def search(self, query: str, filters: dict | None = None) -> list:
        """Search the catalog using full-text and faceted search.

        TODO: Delegate to search infrastructure, apply filters, rank results.
        """
        # TODO: Implement search
        ...

    async def reorder_modules(self, course_id: str, module_order: list) -> None:
        """Update the display order of modules within a course.

        TODO: Batch update positions.
        """
        # TODO: Implement reordering
        ...
