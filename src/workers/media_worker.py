"""Media worker entrypoint — Celery worker for the 'media' queue.

Processes media-related tasks including video transcoding, PDF processing,
SCORM import, transcription generation, and content pipeline operations.

Usage:
    celery -A src.workers.media_worker worker --queues=media --concurrency=2 --loglevel=info

The media queue is configured with lower concurrency due to the CPU-intensive
and memory-heavy nature of media processing tasks (FFmpeg, image rendering).
"""

<<<<<<< HEAD

=======
>>>>>>> 3c40219 (chore: initial commit)
# Import celery app to register this worker
from src.infra.queue.celery_app import celery_app

# Import task modules so their tasks are registered with Celery.
# TODO: Uncomment as modules are implemented.
# import src.modules.content_management.tasks  # noqa: F401

# Media worker configuration notes:
# - Queue: media
# - Recommended concurrency: 1-4 (limited by CPU/memory for transcoding)
# - Tasks: video transcoding, PDF processing, SCORM import, transcription
# - Consider using --max-tasks-per-child=10 to prevent FFmpeg memory leaks
# - May need elevated file descriptors limit (ulimit -n) for large files
