"""AI worker entrypoint — Celery worker for the 'ai' queue.

Processes AI-related tasks including RAG retrieval, embedding generation,
AI-assisted grading, content summarization, and recommendation engine tasks.

Usage:
    celery -A src.workers.ai_worker worker --queues=ai --concurrency=2 --loglevel=info

The AI queue is configured with lower concurrency due to the resource-intensive
nature of AI/ML inference tasks (GPU memory, API rate limits).
"""

# Import celery app to register this worker
from src.infra.queue.celery_app import celery_app

# Import task modules so their tasks are registered with Celery.
# TODO: Uncomment as modules are implemented.
# import src.modules.ai.tasks  # noqa: F401

# AI worker configuration notes:
# - Queue: ai
# - Recommended concurrency: 2-4 (limited by GPU memory or API rate limits)
# - Tasks: embedding generation, RAG retrieval, AI grading, content summarization
# - Consider using prefork pool with --max-tasks-per-child to prevent memory leaks
