"""Catalog API endpoints — CRUD, search, and publish/draft lifecycle for courses.

Provides endpoints for managing the course catalog including course, module,
and lesson CRUD, full-text search, and publish/draft state transitions.
"""

from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/courses")
async def list_courses():
    """List published courses with pagination, filtering, and sorting.

    TODO: Accept PaginationParams, category/skill filters, return PaginatedResponse.
    """
    # TODO: Implement course listing
    ...


@router.post("/courses")
async def create_course():
    """Create a new course in draft state.

    TODO: Validate input, assign creator, set status=draft, return CourseSchema.
    """
    # TODO: Implement course creation
    ...


@router.get("/courses/{course_id}")
async def get_course(course_id: str):
    """Retrieve a single course with its modules and lessons.

    TODO: Eager-load modules and lessons, include enrollment count.
    """
    # TODO: Implement course retrieval
    ...


@router.put("/courses/{course_id}")
async def update_course(course_id: str):
    """Update course metadata.

    TODO: Validate ownership/permissions, emit LessonUpdated event if applicable.
    """
    # TODO: Implement course update
    ...


@router.delete("/courses/{course_id}")
async def delete_course(course_id: str):
    """Soft-delete a course and its child modules/lessons.

    TODO: Check for active enrollments before deletion.
    """
    # TODO: Implement course deletion
    ...


@router.post("/courses/{course_id}/publish")
async def publish_course(course_id: str):
    """Transition a course from draft to published state.

    TODO: Validate completeness (has modules/lessons), emit CoursePublished event.
    """
    # TODO: Implement publish workflow
    ...


@router.post("/courses/{course_id}/unpublish")
async def unpublish_course(course_id: str):
    """Revert a course from published back to draft state.

    TODO: Notify enrolled learners, update search index.
    """
    # TODO: Implement unpublish workflow
    ...


@router.get("/search")
async def search_catalog(q: str = Query(..., min_length=1)):
    """Full-text search across courses, modules, and lessons.

    TODO: Integrate with Elasticsearch/Meilisearch, support faceted search.
    """
    # TODO: Implement catalog search
    ...


@router.get("/courses/{course_id}/modules")
async def list_course_modules(course_id: str):
    """List all modules within a course, ordered by position.

    TODO: Include lesson counts per module.
    """
    # TODO: Implement module listing
    ...


@router.get("/courses/{course_id}/modules/{module_id}/lessons")
async def list_module_lessons(course_id: str, module_id: str):
    """List all lessons within a module, ordered by position.

    TODO: Include content type metadata.
    """
    # TODO: Implement lesson listing
    ...
