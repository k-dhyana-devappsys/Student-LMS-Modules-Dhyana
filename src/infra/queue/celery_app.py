"""Celery application factory with task routing and priority queues."""

from celery import Celery

from src.settings import settings

celery_app = Celery(
    "lms",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "src.modules.ai.*": {"queue": "ai"},
        "src.modules.content_management.*": {"queue": "media"},
        "src.modules.notifications.*": {"queue": "default"},
        "src.modules.enrollment.*": {"queue": "default"},
        "src.modules.analytics.*": {"queue": "default"},
    },
    task_default_queue="default",
)
