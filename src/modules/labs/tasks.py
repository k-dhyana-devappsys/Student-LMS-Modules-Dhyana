"""Labs Celery tasks — background container cleanup and health monitoring.

Periodic tasks for cleaning up expired lab containers, monitoring container
health, and collecting resource usage metrics.
"""

from src.infra.queue.celery_app import celery_app


@celery_app.task(name="labs.cleanup_expired_containers")
def cleanup_expired_containers() -> dict:
    """Find and clean up lab containers that have expired.

    Runs as a periodic task to stop containers that have passed their
    expiration time and release resources.

    TODO: Query expired sessions, stop containers via SandboxManager,
          update session status, emit LabExpired events.

    Returns:
        dict: Summary of cleanup results (count cleaned, errors).
    """
    # TODO: Implement expired container cleanup
    ...


@celery_app.task(name="labs.monitor_container_health")
def monitor_container_health() -> dict:
    """Monitor health of all active lab containers.

    Runs periodically to detect unhealthy containers and take corrective action
    (restart, notify user, or force-stop).

    TODO: Query active sessions, check container health via Docker API,
          handle unhealthy containers, update heartbeat timestamps.

    Returns:
        dict: Summary of health check results.
    """
    # TODO: Implement health monitoring
    ...


@celery_app.task(name="labs.collect_resource_metrics")
def collect_resource_metrics() -> None:
    """Collect resource usage metrics from active containers.

    TODO: Query Docker stats for each active container, store in time-series DB.
    """
    # TODO: Implement metrics collection
    ...
