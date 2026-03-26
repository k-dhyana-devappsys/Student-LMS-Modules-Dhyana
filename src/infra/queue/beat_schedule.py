"""Celery Beat periodic task schedule."""

from celery.schedules import crontab

from src.infra.queue.celery_app import celery_app

celery_app.conf.beat_schedule = {
    "refresh-leaderboards-hourly": {
        "task": "src.modules.gamification.tasks.refresh_leaderboard",
        "schedule": crontab(minute=0),
    },
    "expire-enrollments-daily": {
        "task": "src.modules.enrollment.tasks.expire_enrollments",
        "schedule": crontab(hour=2, minute=0),
    },
    "aggregate-analytics-daily": {
        "task": "src.modules.analytics.tasks.aggregate_daily",
        "schedule": crontab(hour=3, minute=0),
    },
    "cleanup-expired-lab-containers": {
        "task": "src.modules.labs.tasks.cleanup_expired_containers",
        "schedule": crontab(minute="*/10"),
    },
}
