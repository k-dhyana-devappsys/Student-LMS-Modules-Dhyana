"""Enrollment service — business logic for enrollment lifecycle and waitlist processing.

Orchestrates enrollment creation, prerequisite checking, capacity management,
waitlist processing, and enrollment expiration.
"""

from src.shared.base_service import BaseService


class EnrollmentService(BaseService):
    """Service layer for enrollment management operations.

    TODO: Inject EnrollmentRepository, CatalogService, EventBus.
    """

    def __init__(self) -> None:
        super().__init__()
        # TODO: Accept repository and dependent service dependencies

    async def enroll(self, user_id: str, course_id: str):
        """Enroll a learner in a course.

        TODO: Check prerequisites, capacity, create enrollment, emit event.
        """
        # TODO: Implement enrollment
        ...

    async def unenroll(self, user_id: str, course_id: str) -> None:
        """Remove a learner from a course.

        TODO: Soft-delete enrollment, process waitlist, handle refund.
        """
        # TODO: Implement unenrollment
        ...

    async def add_to_waitlist(self, user_id: str, course_id: str):
        """Add a learner to the course waitlist.

        TODO: Check if already enrolled/waitlisted, assign position.
        """
        # TODO: Implement waitlist addition
        ...

    async def process_waitlist(self, course_id: str) -> None:
        """Process waitlist when a spot opens up.

        TODO: Promote next-in-line, send notification, auto-enroll.
        """
        # TODO: Implement waitlist processing
        ...

    async def bulk_enroll(self, user_ids: list, course_id: str) -> dict:
        """Batch enroll multiple learners.

        TODO: Validate all users, batch create, return summary.
        """
        # TODO: Implement bulk enrollment
        ...
