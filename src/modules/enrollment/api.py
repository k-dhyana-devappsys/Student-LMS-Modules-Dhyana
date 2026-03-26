"""Enrollment API endpoints — enroll, unenroll, waitlist, and bulk enrollment.

Manages learner enrollment lifecycle including self-enrollment, admin-assigned
enrollment, waitlist management, and bulk enrollment operations.
"""

from fastapi import APIRouter, Depends

router = APIRouter(prefix="/enrollments", tags=["enrollment"])


@router.post("/enroll")
async def enroll():
    """Enroll a learner in a course.

    TODO: Check prerequisites, capacity, payment status; create enrollment record.
    """
    # TODO: Implement enrollment
    ...


@router.post("/unenroll")
async def unenroll():
    """Remove a learner's enrollment from a course.

    TODO: Validate cancellation policy, refund if applicable, soft-delete record.
    """
    # TODO: Implement unenrollment
    ...


@router.post("/waitlist")
async def add_to_waitlist():
    """Add a learner to the waitlist for a full course.

    TODO: Check if course is at capacity, assign waitlist position.
    """
    # TODO: Implement waitlist addition
    ...


@router.get("/waitlist/{course_id}")
async def get_waitlist(course_id: str):
    """Get the waitlist for a specific course.

    TODO: Return ordered list of waitlisted learners.
    """
    # TODO: Implement waitlist retrieval
    ...


@router.post("/bulk-enroll")
async def bulk_enroll():
    """Bulk enroll multiple learners in one or more courses.

    TODO: Accept CSV/JSON payload, validate all entries, batch create enrollments.
    """
    # TODO: Implement bulk enrollment
    ...


@router.get("/")
async def list_enrollments():
    """List enrollments with filtering by user, course, status.

    TODO: Accept PaginationParams, status filter, return PaginatedResponse.
    """
    # TODO: Implement enrollment listing
    ...


@router.get("/{enrollment_id}")
async def get_enrollment(enrollment_id: str):
    """Get details of a specific enrollment.

    TODO: Include progress summary, completion percentage.
    """
    # TODO: Implement enrollment detail
    ...
