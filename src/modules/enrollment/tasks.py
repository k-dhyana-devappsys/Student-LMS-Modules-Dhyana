"""Enrollment Celery tasks — async processing for waitlist and expiration management.

Background tasks for processing waitlists when spots open up and expiring
enrollments that have passed their deadline.
"""

from src.infra.queue.celery_app import celery_app


@celery_app.task(name="enrollment.process_waitlist")
def process_waitlist(course_id: str) -> dict:
    """Process the waitlist for a course when a spot becomes available.

    Promotes the next learner in line and sends a notification.

    TODO: Load waitlist entries ordered by position, auto-enroll top entry,
          send enrollment confirmation notification.

    Args:
        course_id: The course whose waitlist should be processed.

    Returns:
        dict: Summary of processing results.
    """
    # TODO: Implement waitlist processing
    ...


@celery_app.task(name="enrollment.expire_enrollments")
def expire_enrollments() -> dict:
    """Find and expire enrollments that have passed their expiration date.

    Runs as a periodic task to clean up stale enrollments.

    TODO: Query enrollments where expires_at < now() and status = 'active',
          update status to 'expired', notify affected learners.

    Returns:
        dict: Count of expired enrollments.
    """
    # TODO: Implement enrollment expiration
    ...


@celery_app.task(name="enrollment.send_enrollment_reminder")
def send_enrollment_reminder(enrollment_id: str) -> None:
    """Send a reminder to a learner about an upcoming enrollment deadline.

    TODO: Load enrollment, check deadline proximity, send notification.

    Args:
        enrollment_id: The enrollment to remind about.
    """
    # TODO: Implement reminder sending
    ...
