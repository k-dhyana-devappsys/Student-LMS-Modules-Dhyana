"""Gamification Celery tasks — leaderboard refresh and challenge expiration.

Background tasks for periodically refreshing leaderboard rankings and
expiring completed or timed-out challenges.
"""

from src.infra.queue.celery_app import celery_app


@celery_app.task(name="gamification.refresh_leaderboard")
def refresh_leaderboard(scope: str = "global", period: str = "all_time") -> dict:
    """Refresh the leaderboard rankings.

    Re-computes user rankings based on XP totals and updates the leaderboard
    snapshot table. Runs periodically and after significant XP changes.

    TODO: Aggregate XP transactions, compute rankings, upsert leaderboard records.

    Args:
        scope: Leaderboard scope ('global', 'org', 'cohort', 'course').
        period: Time period ('all_time', 'weekly', 'monthly').

    Returns:
        dict: Summary of refresh results (users_ranked, top_user).
    """
    # TODO: Implement leaderboard refresh
    ...


@celery_app.task(name="gamification.expire_challenges")
def expire_challenges() -> dict:
    """Find and expire challenges that have passed their end date.

    TODO: Query active challenges where ends_at < now(), update status,
          award rewards to participants who met criteria.

    Returns:
        dict: Summary of expired challenges and rewards granted.
    """
    # TODO: Implement challenge expiration
    ...


@celery_app.task(name="gamification.process_achievement_batch")
def process_achievement_batch(user_ids: list) -> dict:
    """Batch evaluate achievement criteria for multiple users.

    Used after bulk operations to check if achievements should be unlocked.

    TODO: Load users, evaluate all achievement criteria, unlock earned ones.

    Args:
        user_ids: List of user IDs to evaluate.

    Returns:
        dict: Summary of achievements unlocked.
    """
    # TODO: Implement batch achievement processing
    ...
