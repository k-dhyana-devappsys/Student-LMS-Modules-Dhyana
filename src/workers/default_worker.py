"""Default worker entrypoint — Celery worker for the 'default' queue.

Processes general-purpose tasks including notifications, enrollment processing,
analytics aggregation, gamification updates, and scheduled maintenance.

Usage:
    celery -A src.workers.default_worker worker --queues=default --concurrency=8 --loglevel=info

The default queue handles the majority of background tasks with standard
concurrency and resource requirements.
"""

# Import celery app to register this worker
from src.infra.queue.celery_app import celery_app

# Import task modules so their tasks are registered with Celery.
# TODO: Uncomment as modules are implemented.
# import src.modules.notifications.tasks  # noqa: F401
# import src.modules.enrollment.tasks  # noqa: F401
# import src.modules.analytics.tasks  # noqa: F401
# import src.modules.gamification.tasks  # noqa: F401
# import src.modules.assessments.tasks  # noqa: F401
# import src.modules.labs.tasks  # noqa: F401

# Default worker configuration notes:
# - Queue: default
# - Recommended concurrency: 4-16 (depends on server resources)
# - Tasks: notifications, enrollment, analytics, gamification, assessments
# - Use prefork pool for CPU-bound tasks, eventlet/gevent for I/O-bound
